"""Inert archive/tree behavioral checks; never load or launch candidate code."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location('index_profile_under_test', Path(__file__).with_name('index_profile.py'))
p = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = p
spec.loader.exec_module(p)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(entries):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w') as stream:
        for name, kind, mode, body in entries:
            member = tarfile.TarInfo(name)
            member.mode = mode
            if kind == 'directory':
                member.type = tarfile.DIRTYPE
            elif kind == 'symlink':
                member.type = tarfile.SYMTYPE
                member.linkname = body
            elif kind == 'special':
                member.type = tarfile.FIFOTYPE
            else:
                member.size = len(body)
            stream.addfile(member, io.BytesIO(body) if kind == 'regular' else None)
    return output.getvalue()


class IndexProfileBoundary(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='raggard-index-inert-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.base = self.root / 'base'
        self.base.mkdir(mode=0o700)
        self.destination = self.root / 'combined'
        self.base_entries = [('.', 'directory', 0o755, b''), ('usr', 'directory', 0o755, b''),
                             ('usr/native', 'regular', 0o755, b'inert native bytes'),
                             ('usr/alias', 'symlink', 0o777, 'native')]
        self.extension_entries = [('.', 'directory', 0o755, b''), ('usr', 'directory', 0o755, b''),
                                  ('usr/vector', 'regular', 0o644, b'inert vector bytes')]

    def inputs(self):
        base, _ = p._parse_tar(archive(self.base_entries))
        extension, payload = p._parse_tar(archive(self.extension_entries))
        combined = p._merge(base, extension)
        (self.base / 'usr').mkdir(mode=0o755)
        (self.base / 'usr/native').write_bytes(b'inert native bytes')
        (self.base / 'usr/native').chmod(0o755)
        (self.base / 'usr/alias').symlink_to('native')
        return base, extension, payload, combined

    def test_valid_copy_preserves_alias_bytes_and_disjoint_union(self):
        base, extension, payload, combined = self.inputs()
        p._copy_tree(self.destination, self.base, base, extension, payload)
        p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())
        self.assertEqual(os.readlink(self.destination / 'usr/alias'), 'native')
        self.assertEqual((self.destination / 'usr/vector').read_bytes(), b'inert vector bytes')
        self.assertNotEqual((self.destination / 'usr/native').stat().st_ino, (self.base / 'usr/native').stat().st_ino)
        self.assertEqual(len([r for r in combined.values() if r['type'] != 'directory']), 3)
        self.assertEqual((self.base / 'usr/native').read_bytes(), b'inert native bytes')

    def test_authenticated_internal_dangling_documentation_link_is_preserved(self):
        for name in ['usr/share', 'usr/share/doc', 'usr/share/doc/postgresql-16']:
            self.base_entries.append((name, 'directory', 0o755, b''))
        name = 'usr/share/doc/postgresql-16/README.Debian.gz'
        target = '../postgresql-common/README.Debian.gz'
        self.base_entries.append((name, 'symlink', 0o777, target))
        base, extension, payload, combined = self.inputs()
        (self.base / name).parent.mkdir(parents=True)
        for parent in ['usr/share', 'usr/share/doc', 'usr/share/doc/postgresql-16']:
            (self.base / parent).chmod(0o755)
        (self.base / name).symlink_to(target)
        p._copy_tree(self.destination, self.base, base, extension, payload)
        p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())
        self.assertEqual(os.readlink(self.destination / name), target)

    def test_unapproved_dangling_link_rejected(self):
        records, _ = p._parse_tar(archive([('.', 'directory', 0o755, b''), ('dangling', 'symlink', 0o777, 'missing')]))
        with self.assertRaises(ValueError):
            p._merge(records, {})

    def test_existing_destination_is_never_overwritten(self):
        base, extension, payload, _ = self.inputs()
        self.destination.mkdir()
        sentinel = self.destination / 'sentinel'
        sentinel.write_bytes(b'keep')
        with self.assertRaises((ValueError, FileExistsError)):
            p._copy_tree(self.destination, self.base, base, extension, payload)
        self.assertEqual(sentinel.read_bytes(), b'keep')

    def test_archive_rejects_duplicate_special_setid_and_escaping_members(self):
        variants = [self.extension_entries + [self.extension_entries[-1]],
                    self.extension_entries + [('usr/fifo', 'special', 0o644, b'')],
                    [('.', 'directory', 0o755, b''), ('bad', 'regular', 0o4755, b'x')],
                    [('../escape', 'regular', 0o644, b'x')],
                    [('/absolute', 'regular', 0o644, b'x')],
                    [('usr//odd', 'regular', 0o644, b'x')],
                    [('alias', 'symlink', 0o777, '/etc/passwd')],
                    [('alias', 'symlink', 0o777, '../escape')]]
        for entries in variants:
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                p._parse_tar(archive(entries))

    def test_merge_rejects_file_collisions_and_directory_conflicts(self):
        base, _, _, _ = self.inputs()
        for entries in [[('.', 'directory', 0o755, b''), ('usr', 'directory', 0o755, b''), ('usr/native', 'regular', 0o755, b'inert native bytes')],
                        [('.', 'directory', 0o755, b''), ('usr', 'regular', 0o644, b'x')],
                        [('.', 'directory', 0o755, b''), ('usr', 'directory', 0o700, b'')]]:
            extension, _ = p._parse_tar(archive(entries))
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                p._merge(base, extension)

    def test_missing_ancestor_and_symlink_ancestor_rejected(self):
        for entries in [[('.', 'directory', 0o755, b''), ('missing/file', 'regular', 0o644, b'x')],
                        [('.', 'directory', 0o755, b''), ('alias', 'symlink', 0o777, 'real'), ('alias/file', 'regular', 0o644, b'x')]]:
            records, _ = p._parse_tar(archive(entries))
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                p._merge(records, {})

    def test_tree_rejects_wrong_bytes_mode_extra_directory_and_missing_member(self):
        base, extension, payload, combined = self.inputs()
        p._copy_tree(self.destination, self.base, base, extension, payload)
        target = self.destination / 'usr/vector'
        for mutation, repair in [(lambda: target.write_bytes(b'changed'), lambda: target.write_bytes(b'inert vector bytes')),
                                 (lambda: target.chmod(0o600), lambda: target.chmod(0o644)),
                                 (lambda: (self.destination / 'extra').mkdir(), lambda: (self.destination / 'extra').rmdir()),
                                 (lambda: target.unlink(), lambda: target.write_bytes(b'inert vector bytes'))]:
            mutation()
            with self.assertRaises(ValueError):
                p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())
            repair()

    def test_tree_rejects_special_setid_wrong_ownership_and_root_mode(self):
        base, extension, payload, combined = self.inputs()
        p._copy_tree(self.destination, self.base, base, extension, payload)
        os.mkfifo(self.destination / 'fifo')
        with self.assertRaises(ValueError):
            p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())
        (self.destination / 'fifo').unlink()
        with self.assertRaises(ValueError):
            p._verify_tree(self.destination, combined, 0o700, os.getuid() + 1, os.getgid())
        self.destination.chmod(0o755)
        with self.assertRaises(ValueError):
            p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())

    def test_copy_rejects_changed_source_before_destination_creation(self):
        base, extension, payload, _ = self.inputs()
        (self.base / 'usr/native').write_bytes(b'forged source')
        with self.assertRaises(ValueError):
            p._copy_tree(self.destination, self.base, base, extension, payload)
        self.assertFalse(self.destination.exists())

    def test_artifact_reader_rejects_forgery_symlink_and_setid(self):
        target = self.root / 'manifest.json'
        target.write_bytes(b'{}')
        self.assertEqual(p._read(target, digest(b'{}')), b'{}')
        with self.assertRaises(ValueError):
            p._read(target, digest(b'forged'))
        target.chmod(0o4644)
        with self.assertRaises(ValueError):
            p._read(target, digest(b'{}'))
        target.unlink()
        target.symlink_to('/etc/passwd')
        with self.assertRaises(ValueError):
            p._read(target)

    def test_public_verification_rejects_wrong_run_before_input_access(self):
        for run in [Path('/tmp/wrong'), Path('/tmp/raggard-resume-02/pgdg16-namespace-other'), Path('relative'),
                    Path('/tmp/raggard-resume-02/pgdg16-namespace-index13-')]:
            with patch.object(p, '_inputs', side_effect=AssertionError('input access')), self.subTest(run=run):
                with self.assertRaises(ValueError):
                    p.verify_index(run)

    def test_inventory_rejects_missing_control_sql_library_and_changed_bytes(self):
        entries = [('.', 'directory', 0o755, b''),
                   ('vector.control', 'regular', 0o644, b'version'),
                   ('vector.sql', 'regular', 0o644, b'sql'),
                   ('vector.so', 'regular', 0o644, b'inert')]
        records, _ = p._parse_tar(archive(entries))
        retained = [{'name': k, 'mode': v['mode'], 'type': 'file' if v['type'] == 'regular' else v['type'],
                     'size': v.get('bytes', 0), **({'sha256': v['sha256']} if 'sha256' in v else {})}
                    for k, v in records.items()]
        p._check_inventory(records, retained)
        for missing in ['vector.control', 'vector.sql', 'vector.so']:
            altered = dict(records)
            del altered[missing]
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                p._check_inventory(altered, retained)
        altered = {k: dict(v) for k, v in records.items()}
        altered['vector.so']['sha256'] = digest(b'other')
        with self.assertRaises(ValueError):
            p._check_inventory(altered, retained)
        with self.assertRaises(ValueError):
            p._check_inventory(records, retained + [retained[-1]])

    def test_archive_reference_rejects_missing_changed_or_wrong_size(self):
        target = self.root / 'inert.deb'
        reference = {'path': str(target), 'sha256': digest(b'inert'), 'bytes': 5}
        with self.assertRaises(FileNotFoundError):
            p._reference(reference)
        target.write_bytes(b'other')
        with self.assertRaises(ValueError):
            p._reference(reference)
        target.write_bytes(b'inert')
        reference['bytes'] = 6
        with self.assertRaises(ValueError):
            p._reference(reference)

    def test_manifest_and_namespace_pins_precede_import(self):
        manifest = self.root / 'manifest.json'
        source = self.root / 'namespace.py'
        source.write_text("raise AssertionError('UNTRUSTED SOURCE EXECUTED')")
        record = {'profile': 'pgdg16-index', 'combined_root': str(p.COMBINED_ROOT),
                  'owner': {'uid': os.getuid(), 'gid': os.getgid()}, 'combined_root_mode': '0o700'}
        manifest.write_text(json.dumps(record))
        with patch.object(p, '_check_host'), patch.object(p, 'MANIFEST', manifest), \
                patch.object(p, 'MANIFEST_SHA', digest(b'not this manifest')), \
                patch.object(p, 'NAMESPACE', source):
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                p._inputs(Path('/tmp/inert'))
        with patch.object(p, '_check_host'), patch.object(p, 'MANIFEST', manifest), \
                patch.object(p, 'MANIFEST_SHA', digest(manifest.read_bytes())), \
                patch.object(p, 'NAMESPACE', source):
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                p._inputs(Path('/tmp/inert'))

    def test_host_rejects_loader_controls_flags_and_early_selected_imports(self):
        valid_flags = SimpleNamespace(isolated=True, no_site=True, dont_write_bytecode=True)
        with patch.dict(os.environ, p.CLEAN_ENV, clear=True), patch.object(p.sys, 'flags', valid_flags), \
                patch.object(p, '_read', return_value=b'host'):
            p._check_host()
            os.environ['LD_PRELOAD'] = '/tmp/inert.so'
            with self.assertRaises(ValueError):
                p._check_host()
            del os.environ['LD_PRELOAD']
            valid_flags.no_site = False
            with self.assertRaises(ValueError):
                p._check_host()
            valid_flags.no_site = True
            with patch.dict(sys.modules, {'psycopg': object()}):
                with self.assertRaises(ValueError):
                    p._check_host()

    def test_proof_only_returned_after_full_tree_and_checked_namespace_preserved(self):
        base_records, extension, payload, combined = self.inputs()
        p._copy_tree(self.destination, self.base, base_records, extension, payload)
        run = SimpleNamespace(root=self.root / 'run')
        base_proof, namespace = SimpleNamespace(run=run), object()
        manifest = {'combined_root_mode': '0o700', 'owner': {'uid': os.getuid(), 'gid': os.getgid()},
                    'combined_tree_sha256': 'tree-proof', 'extension_archive': {'sha256': 'archive-proof'},
                    'extension_inventory': {'sha256': 'inventory-proof'},
                    'extension_library': {'path': 'usr/vector', 'sha256': digest(b'inert vector bytes')}}
        result = (base_proof, namespace, manifest, base_records, extension, payload, combined)
        with patch.object(p, '_run'), patch.object(p, '_inputs', return_value=result), \
                patch.object(p, 'COMBINED_ROOT', self.destination):
            proof, observed_namespace = p.verify_index(run.root)
            self.assertIs(proof.base, base_proof)
            self.assertIs(observed_namespace, namespace)
            self.assertFalse(run.root.exists())
            self.assertEqual(p.index_native_environment(proof)['LD_LIBRARY_PATH'], str(self.destination / 'usr/lib/x86_64-linux-gnu'))
            (self.destination / 'usr/vector').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                p.verify_index(run.root)

    def test_preparation_returns_reverified_proof_and_rejects_existing_root(self):
        base_records, extension, payload, combined = self.inputs()
        base_proof = SimpleNamespace(native=SimpleNamespace(inputs=SimpleNamespace(native_root=self.base)))
        result = (base_proof, object(), {}, base_records, extension, payload, combined)
        marker = object()
        with patch.object(p, '_run'), patch.object(p, '_inputs', return_value=result), \
                patch.object(p, 'COMBINED_ROOT', self.destination), \
                patch.object(p, 'verify_index', return_value=marker) as checked:
            self.assertIs(p.prepare_index(self.root / 'run'), marker)
            checked.assert_called_once_with(self.root / 'run')
            with self.assertRaises(FileExistsError):
                p.prepare_index(self.root / 'run')
            self.assertEqual(checked.call_count, 1)

    def test_symlink_destination_and_escape_after_copy_rejected(self):
        base, extension, payload, combined = self.inputs()
        self.destination.symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(FileExistsError):
            p._copy_tree(self.destination, self.base, base, extension, payload)
        self.destination.unlink()
        p._copy_tree(self.destination, self.base, base, extension, payload)
        alias = self.destination / 'usr/alias'
        alias.unlink()
        alias.symlink_to('/etc/passwd')
        with self.assertRaises(ValueError):
            p._verify_tree(self.destination, combined, 0o700, os.getuid(), os.getgid())

    def test_builder_rejects_tampered_profile_before_import(self):
        builder = self.root / 'prepare_index.py'
        builder.write_bytes(Path(__file__).with_name('prepare_index.py').read_bytes())
        (self.root / 'index_profile.py').write_text("raise AssertionError('UNTRUSTED PROFILE EXECUTED')")
        result = subprocess.run(['/usr/bin/python3.12', '-I', '-B', '-S', str(builder), '--run', '/tmp/inert'],
                                env=p.CLEAN_ENV, capture_output=True, text=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Builder input digest mismatch', result.stderr)
        self.assertNotIn('UNTRUSTED PROFILE EXECUTED', result.stderr)

    def test_builder_rejects_unclean_startup_before_profile_import(self):
        builder = self.root / 'prepare_index.py'
        builder.write_bytes(Path(__file__).with_name('prepare_index.py').read_bytes())
        result = subprocess.run(['/usr/bin/python3.12', '-I', '-B', '-S', str(builder), '--run', '/tmp/inert'],
                                env={**p.CLEAN_ENV, 'PYTHONPATH': '/tmp/untrusted'}, capture_output=True, text=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('exact clean environment', result.stderr)
        self.assertNotIn('FileNotFoundError', result.stderr)

    def test_artifact_ancestor_symlink_rejected(self):
        real = self.root / 'real'
        real.mkdir()
        (real / 'artifact').write_bytes(b'good')
        alias = self.root / 'alias'
        alias.symlink_to(real, target_is_directory=True)
        with self.assertRaises(ValueError):
            p._read(alias / 'artifact', digest(b'good'))

    def test_native_environment_requires_proof_type(self):
        with self.assertRaises(TypeError):
            p.index_native_environment(object())


if __name__ == '__main__':
    unittest.main()
