import importlib.util
import io
import hashlib
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('restore_history', Path(__file__).with_name('restore_history.py'))
restore = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = restore
SPEC.loader.exec_module(restore)


def tar_bytes(entries):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w') as archive:
        for name, kind, payload, mode in entries:
            item = tarfile.TarInfo(name)
            item.mode = mode
            if kind == 'file':
                item.size = len(payload)
                archive.addfile(item, io.BytesIO(payload))
            else:
                item.type = {'dir': tarfile.DIRTYPE, 'link': tarfile.SYMTYPE,
                             'hardlink': tarfile.LNKTYPE, 'fifo': tarfile.FIFOTYPE,
                             'device': tarfile.CHRTYPE}[kind]
                item.linkname = payload if kind in ('link', 'hardlink') else ''
                archive.addfile(item)
    return output.getvalue()


class RestorationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='rgpg-restore-test-')
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / 'native-root'

    def test_internal_parent_relative_documentation_links_are_preserved(self):
        raw = tar_bytes([
            ('./', 'dir', '', 0o755),
            ('usr/share/doc/postgresql-client-16/changelog.Debian.gz', 'file', b'changelog', 0o644),
            ('usr/share/doc/postgresql-16/README.Debian.gz', 'link', '../postgresql-common/README.Debian.gz', 0o777),
            ('usr/share/doc/postgresql-16/changelog.Debian.gz', 'link', '../postgresql-client-16/changelog.Debian.gz', 0o777),
        ])
        restore.extract_tars([raw], self.root)
        self.assertEqual((self.root / 'usr/share/doc/postgresql-16/changelog.Debian.gz').read_bytes(), b'changelog')
        dangling = self.root / 'usr/share/doc/postgresql-16/README.Debian.gz'
        self.assertTrue(dangling.is_symlink())
        self.assertFalse(dangling.exists())
        self.assertEqual(os.readlink(dangling), '../postgresql-common/README.Debian.gz')

    def test_libpq_link_chain_and_identical_duplicate_directory(self):
        first = tar_bytes([
            ('usr/lib', 'dir', '', 0o755),
            ('usr/lib/x86_64-linux-gnu/libpq.so.5.16', 'file', b'inert fixture', 0o644),
            ('usr/lib/x86_64-linux-gnu/libpq.so.5', 'link', 'libpq.so.5.16', 0o777),
        ])
        second = tar_bytes([('usr/lib', 'dir', '', 0o755)])
        inventory = restore.extract_tars([first, second], self.root)
        updated = restore.add_alias(self.root, inventory)
        self.assertEqual((self.root / restore.ALIAS).read_bytes(), b'inert fixture')
        self.assertEqual(os.readlink(self.root / restore.ALIAS), 'libpq.so.5')
        self.assertEqual(restore.verify_tree(self.root, updated)['member_count'], 3)

    def test_dangerous_member_paths_rejected_before_staging_exists(self):
        for name in ('/escape', '../escape', 'safe/../escape', 'safe/../../escape'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    restore.extract_tars([tar_bytes([(name, 'file', b'bad', 0o644)])], self.root)
                self.assertFalse(self.root.exists())

    def test_absolute_escaping_and_cyclic_links_are_rejected(self):
        cases = [
            [('link', 'link', '/outside', 0o777)],
            [('link', 'link', '../outside', 0o777)],
            [('dir/link', 'link', '../../outside', 0o777)],
            [('dir/link', 'link', '../intermediate/../../outside', 0o777),
             ('intermediate', 'link', '.', 0o777)],
            [('a', 'link', 'a', 0o777)],
            [('a', 'link', 'b', 0o777), ('b', 'link', 'a', 0o777)],
            [('a', 'link', 'b/more', 0o777), ('b', 'link', 'a', 0o777)],
        ]
        for entries in cases:
            with self.subTest(entries=entries):
                with self.assertRaises(ValueError):
                    restore.extract_tars([tar_bytes(entries)], self.root)
                self.assertFalse(self.root.exists())

    def test_file_through_symlink_ancestor_rejected_across_archives(self):
        archives = [tar_bytes([('alias', 'link', 'inside', 0o777)]),
                    tar_bytes([('alias/payload', 'file', b'bad', 0o644)])]
        with self.assertRaises(ValueError):
            restore.extract_tars(archives, self.root)
        self.assertFalse(self.root.exists())

    def test_file_ancestor_rejected(self):
        with self.assertRaises(ValueError):
            restore.extract_tars([tar_bytes([
                ('parent', 'file', b'not a directory', 0o644),
                ('parent/child', 'file', b'bad', 0o644),
            ])], self.root)
        self.assertFalse(self.root.exists())

    def test_unsupported_and_setid_members_rejected(self):
        entries = [('bad', kind, 'target', 0o644) for kind in ('hardlink', 'fifo', 'device')]
        entries += [('bad', 'file', b'bad', mode) for mode in (0o4755, 0o2755)]
        entries += [('bad', 'dir', '', 0o4755), ('bad', 'link', 'target', 0o4777)]
        for entry in entries:
            with self.subTest(entry=entry):
                with self.assertRaises(ValueError):
                    restore.extract_tars([tar_bytes([entry])], self.root)
                self.assertFalse(self.root.exists())

    def test_conflicting_duplicates_rejected_before_extraction(self):
        cases = [
            (('same', 'file', b'a', 0o644), ('same', 'file', b'b', 0o644)),
            (('same', 'link', 'a', 0o777), ('same', 'link', 'b', 0o777)),
            (('same', 'file', b'a', 0o644), ('same', 'dir', '', 0o755)),
            (('same', 'file', b'a', 0o644), ('same', 'file', b'a', 0o755)),
        ]
        for first, second in cases:
            with self.subTest(first=first, second=second):
                with self.assertRaises(ValueError):
                    restore.extract_tars([tar_bytes([first]), tar_bytes([second])], self.root)
                self.assertFalse(self.root.exists())

    def test_existing_staging_and_symlink_parent_rejected(self):
        raw = tar_bytes([('file', 'file', b'payload', 0o644)])
        self.root.mkdir()
        (self.root / 'sentinel').write_bytes(b'keep')
        with self.assertRaises(ValueError):
            restore.extract_tars([raw], self.root)
        self.assertEqual((self.root / 'sentinel').read_bytes(), b'keep')
        alias = self.base / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            restore.extract_tars([raw], alias / 'new')
        self.assertFalse((self.root / 'new').exists())

    def test_inventory_detects_altered_missing_and_extra_files(self):
        inventory = restore.extract_tars([tar_bytes([('file', 'file', b'original', 0o644)])], self.root)
        (self.root / 'file').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            restore.verify_tree(self.root, inventory)
        (self.root / 'file').write_bytes(b'original')
        (self.root / 'extra').write_bytes(b'extra')
        with self.assertRaises(ValueError):
            restore.verify_tree(self.root, inventory)
        (self.root / 'extra').unlink()
        (self.root / 'file').unlink()
        with self.assertRaises(ValueError):
            restore.verify_tree(self.root, inventory)

    def test_inventory_rejects_changed_literal_link_even_if_same_resolution(self):
        inventory = restore.extract_tars([tar_bytes([
            ('file', 'file', b'original', 0o644), ('link', 'link', 'file', 0o777),
        ])], self.root)
        (self.root / 'link').unlink()
        (self.root / 'link').symlink_to('./file')
        with self.assertRaises(ValueError):
            restore.verify_tree(self.root, inventory)

    def test_truncated_tar_and_expansion_bounds_rejected(self):
        raw = tar_bytes([('file', 'file', b'x' * 600, 0o644)])
        with self.assertRaises((ValueError, tarfile.TarError)):
            restore.extract_tars([raw[:700]], self.root)
        self.assertFalse(self.root.exists())
        with patch.object(restore, 'MAX_FILE', 599):
            with self.assertRaises(ValueError):
                restore.extract_tars([raw], self.root)
        with patch.object(restore, 'MAX_MEMBERS', 0):
            with self.assertRaises(ValueError):
                restore.extract_tars([raw], self.root)
        with patch.object(restore, 'MAX_TAR', 100):
            with self.assertRaises(ValueError):
                restore.extract_tars([raw], self.root)
        self.assertFalse(self.root.exists())

    def test_archive_hash_size_and_symlink_guards(self):
        path = self.base / 'one.deb'
        path.write_bytes(b'original archive')
        record = {'archive': '/old/one.deb', 'bytes': len(b'original archive'),
                  'sha256': hashlib.sha256(b'original archive').hexdigest()}
        verified = restore.verified_archives([record], self.base)
        self.assertEqual(verified[0].data, b'original archive')
        for body in (b'original archivE', b'original'):
            path.write_bytes(body)
            with self.assertRaises(ValueError):
                restore.verified_archives([record], self.base)
        path.unlink()
        actual = self.base / 'actual'
        actual.write_bytes(b'original archive')
        path.symlink_to(actual)
        with self.assertRaises(ValueError):
            restore.verified_archives([record], self.base)

    def test_every_archive_checked_before_any_decoder_call(self):
        records = []
        for name in ('one.deb', 'two.deb'):
            body = name.encode()
            (self.base / name).write_bytes(body)
            records.append({'archive': name, 'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()})
        manifest = self.base / 'manifest.json'
        raw = json.dumps({'records': records}).encode()
        manifest.write_bytes(raw)
        (self.base / 'two.deb').write_bytes(b'altered')
        with patch.object(restore, 'MANIFEST_SHA256', hashlib.sha256(raw).hexdigest()):
            with patch.object(restore, 'decode_archive') as decoder:
                with self.assertRaises(ValueError):
                    restore.restore_fixture(manifest, self.base, self.base / 'staging',
                                            self.base / 'destination', self.base / 'preserved')
        decoder.assert_not_called()
        self.assertFalse((self.base / 'staging').exists())

    def test_verification_rejects_unsafe_file_and_directory_modes(self):
        inventory = restore.extract_tars([tar_bytes([('dir/file', 'file', b'safe', 0o644)])], self.root)
        for name in ('dir/file', 'dir'):
            path = self.root / name
            original = path.stat().st_mode & 0o777
            path.chmod(original | 0o4000)
            with self.assertRaises(ValueError):
                restore.verify_tree(self.root, inventory)
            path.chmod(original)
        self.assertEqual(restore.verify_tree(self.root, inventory)['member_count'], 1)

    def test_real_decoder_assembles_and_promotes_synthetic_fixture(self):
        def deb_bytes(payload):
            members = [('debian-binary', b'2.0\n'),
                       ('control.tar', tar_bytes([('control', 'file', b'Package: inert\n', 0o644)])),
                       ('data.tar', payload)]
            output = bytearray(b'!<arch>\n')
            for name, body in members:
                header = f'{name + "/":<16}{0:<12}{0:<6}{0:<6}{"100644":<8}{len(body):<10}`\n'.encode()
                output.extend(header + body + (b'\n' if len(body) % 2 else b''))
            return bytes(output)
        contents = [
            [('usr/lib/x86_64-linux-gnu/libpq.so.5.16', 'file', b'inert library marker', 0o644),
             ('usr/lib/x86_64-linux-gnu/libpq.so.5', 'link', 'libpq.so.5.16', 0o777)],
            [(f'usr/share/fixture/{index}', 'file', b'inert', 0o644) for index in range(1576)],
            [('usr/share/client', 'file', b'inert', 0o644)],
        ]
        records = []
        for index, entries in enumerate(contents):
            name = f'fixture-{index}.deb'
            raw = deb_bytes(tar_bytes(entries))
            (self.base / name).write_bytes(raw)
            records.append({'archive': '/historical/' + name, 'bytes': len(raw),
                            'sha256': hashlib.sha256(raw).hexdigest()})
        raw = json.dumps({'records': records}).encode()
        manifest = self.base / 'manifest.json'
        manifest.write_bytes(raw)
        staging, destination, preserved = (self.base / name for name in ('staging', 'destination', 'preserved'))
        destination.mkdir()
        (destination / 'prior').write_bytes(b'preserve me')
        with patch.object(restore, 'MANIFEST_SHA256', hashlib.sha256(raw).hexdigest()):
            receipt = restore.restore_fixture(manifest, self.base, staging, destination, preserved)
        self.assertEqual(receipt['base_inventory']['member_count'], 1579)
        self.assertEqual(receipt['with_alias']['member_count'], 1580)
        self.assertEqual((preserved / 'prior').read_bytes(), b'preserve me')
        self.assertEqual((destination / 'native-root' / restore.ALIAS).read_bytes(), b'inert library marker')
        self.assertFalse(staging.exists())
        for record in records:
            name = Path(record['archive']).name
            self.assertEqual((destination / 'native-archives' / name).read_bytes(), (self.base / name).read_bytes())

    def test_preservation_then_promotion_keeps_partial_bytes(self):
        staging, destination, preserved = (self.base / name for name in ('staging', 'destination', 'preserved'))
        staging.mkdir(mode=0o700)
        destination.mkdir(mode=0o700)
        (staging / 'new').write_bytes(b'new bytes')
        (destination / 'partial').write_bytes(b'old bytes')
        receipt = restore.promote(staging, destination, preserved)
        self.assertEqual((destination / 'new').read_bytes(), b'new bytes')
        self.assertEqual((preserved / 'partial').read_bytes(), b'old bytes')
        self.assertFalse(staging.exists())
        self.assertEqual(receipt['preserved_partial'], str(preserved))

    def test_existing_preservation_and_invalid_destination_do_not_mutate(self):
        staging, destination, preserved = (self.base / name for name in ('staging', 'destination', 'preserved'))
        staging.mkdir()
        destination.mkdir()
        preserved.mkdir()
        with self.assertRaises(ValueError):
            restore.promote(staging, destination, preserved)
        self.assertTrue(staging.exists())
        self.assertTrue(destination.exists())
        other_preserved = self.base / 'other-preserved'
        destination.rmdir()
        destination.write_bytes(b'keep')
        with self.assertRaises(ValueError):
            restore.promote(staging, destination, other_preserved)
        self.assertEqual(destination.read_bytes(), b'keep')
        self.assertTrue(staging.exists())
        self.assertFalse(other_preserved.exists())

    def test_failed_promotion_retains_staging_and_preserved_partial(self):
        staging, destination, preserved = (self.base / name for name in ('staging', 'destination', 'preserved'))
        staging.mkdir()
        destination.mkdir()
        (staging / 'new').write_bytes(b'new')
        (destination / 'old').write_bytes(b'old')
        rename = Path.rename
        def fail_staging(path, target):
            if path == staging:
                raise OSError('synthetic promotion failure')
            return rename(path, target)
        with patch.object(Path, 'rename', fail_staging):
            with self.assertRaises(OSError):
                restore.promote(staging, destination, preserved)
        self.assertEqual((staging / 'new').read_bytes(), b'new')
        self.assertEqual((preserved / 'old').read_bytes(), b'old')
        self.assertFalse(destination.exists())

    def test_fresh_destination_and_distinct_sibling_guard(self):
        staging, destination, preserved = (self.base / name for name in ('staging', 'destination', 'preserved'))
        staging.mkdir()
        (staging / 'new').write_bytes(b'new')
        with self.assertRaises(ValueError):
            restore.promote(staging, staging, preserved)
        with self.assertRaises(ValueError):
            restore.promote(staging, destination, self.base / 'nested' / 'preserved')
        receipt = restore.promote(staging, destination, preserved)
        self.assertEqual((destination / 'new').read_bytes(), b'new')
        self.assertIsNone(receipt['preserved_partial'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
