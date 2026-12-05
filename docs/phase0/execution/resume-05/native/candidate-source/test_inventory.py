"""Behavior checks for inert artifact inspection; no candidate imports."""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import zipfile
import os
from pathlib import Path
import runpy
import tempfile
import unittest

MODULE = Path(os.environ.get('NATIVE_COLLECTOR', Path(__file__).with_name('inventory.py')))
API = runpy.run_path(str(MODULE))


class InputControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / 'artifact'
        self.file.write_bytes(b'abc')
        self.digest = 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'

    def test_verified_bytes_positive_control(self):
        self.assertEqual(API['read_verified'](self.file, self.digest, 3), b'abc')

    def test_altered_bytes_rejected(self):
        self.file.write_bytes(b'abd')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            API['read_verified'](self.file, self.digest, 3)

    def test_symlink_input_rejected(self):
        link = self.root / 'link'
        link.symlink_to(self.file)
        with self.assertRaisesRegex(ValueError, 'linked'):
            API['read_verified'](link, self.digest, 3)

    def test_oversized_input_rejected(self):
        with self.assertRaisesRegex(ValueError, 'oversized'):
            API['read_verified'](self.file, self.digest, 2)

    def test_safe_member_positive_control(self):
        self.assertEqual(API['member_path']('./usr/lib/libexample.so'), 'usr/lib/libexample.so')

    def test_traversal_member_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsafe'):
            API['member_path']('../outside')


class ArchiveControls(unittest.TestCase):
    def tar(self, name='usr/lib/example.so', data=b'\x7fELFdemo', link=None):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode='w') as archive:
            info = tarfile.TarInfo(name)
            if link is None:
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
            else:
                info.type = tarfile.SYMTYPE
                info.linkname = link
                archive.addfile(info)
        stream.seek(0)
        return stream

    def test_regular_member_bytes_without_extraction(self):
        self.assertEqual(list(API['tar_members'](self.tar())),
                         [('usr/lib/example.so', None, b'\x7fELFdemo')])

    def test_safe_relative_symlink_is_reported_without_following(self):
        self.assertEqual(list(API['tar_members'](self.tar(link='example.so.1'))),
                         [('usr/lib/example.so', {'target': 'usr/lib/example.so.1', 'status': 'not_followed'}, None)])

    def test_escaping_symlink_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsafe archive link'):
            list(API['tar_members'](self.tar(link='../../../escape')))

    def test_absolute_member_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsafe archive member'):
            list(API['tar_members'](self.tar(name='/tmp/escape')))

    def test_traversal_member_rejected_before_read(self):
        with self.assertRaisesRegex(ValueError, 'unsafe archive member'):
            list(API['tar_members'](self.tar(name='../escape')))

    def test_oversized_member_rejected(self):
        with self.assertRaisesRegex(ValueError, 'oversized archive member'):
            list(API['tar_members'](self.tar(), limit=7))


class EvidenceControls(unittest.TestCase):
    def test_dpkg_diversions_are_evidence_not_package_names(self):
        text = ('diversion by libreadline8t64 from: /lib/libreadline.so.8\n'
                'diversion by libreadline8t64 to: /lib/libreadline.so.8.usr-is-merged\n'
                'libreadline8t64:amd64: /usr/lib/libreadline.so.8.2\n')
        result = API['package_owners'](text, ['/lib/libreadline.so.8', '/usr/lib/libreadline.so.8.2'])
        self.assertEqual(result['packages'], ['libreadline8t64:amd64'])
        self.assertEqual(result['diversions'], text.splitlines()[:2])

    def test_direct_elf_dependency_is_observed(self):
        observed = API['parse_dynamic_section']('Dynamic section at offset 0x100:\n 0x1 (NEEDED) Shared library: [libdemo.so.1]\n')
        self.assertEqual(observed, {'needed': ['libdemo.so.1'], 'search_paths': [],
                                    'static_and_vendored_closure': 'unresolved'})

    def test_no_dynamic_dependencies_does_not_approve_static_closure(self):
        self.assertEqual(API['parse_dynamic_section']('There is no dynamic section in this file.\n'),
                         {'needed': [], 'search_paths': [], 'static_and_vendored_closure': 'unresolved'})

    def test_malformed_readelf_does_not_become_empty_dependencies(self):
        with self.assertRaisesRegex(ValueError, 'malformed'):
            API['parse_dynamic_section']('Dynamic section\n (NEEDED) no bracketed library name')
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            API['parse_dynamic_section']('')

    def test_multiple_loader_candidates_are_ambiguous(self):
        cache = API['parse_loader_cache']('  libdemo.so.1 (libc6,x86-64) => /lib/libdemo.so.1\n  libdemo.so.1 (libc6) => /usr/lib/libdemo.so.1\n')
        result = API['resolution']('libdemo.so.1', cache)
        self.assertEqual(result['status'], 'ambiguous')
        self.assertEqual([x['path'] for x in result['candidates']], ['/lib/libdemo.so.1', '/usr/lib/libdemo.so.1'])
        self.assertEqual(result['runtime_linkage'], 'not_observed')
        self.assertEqual(API['resolution']('absent.so', cache)['status'], 'missing')

    def test_notice_positive_and_blank_control(self):
        valid = API['notice']('wheel:demo', 'LICENSE', b'abc')
        self.assertEqual(valid['sha256'], 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
        self.assertEqual(valid['text'], 'abc')
        self.assertEqual(valid['text_status'], 'present_unreviewed')
        self.assertEqual(API['notice']('wheel:demo', 'LICENSE', b' \n')['text_status'], 'missing')

    def test_cli_rejects_omitted_native_manifest_before_tool_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / 'manifest.json'
            manifest.write_text('{"records": []}')
            out = root / 'out'
            cmd = [sys.executable, '-I', '-B', '-O', str(MODULE),
                   '--archives', tmp, '--native-root', tmp, '--native-manifest', str(manifest),
                   '--wheel-inventory', str(manifest), '--wheels', tmp, '--evidence-dir', str(out)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads((out / 'inventory.json').read_text())
            self.assertEqual(report['status'], 'invalid_or_incomplete_input')
            self.assertEqual(report['commands'], [])
            self.assertEqual(report['error'], 'ValueError: artifact hash mismatch')
            self.assertEqual(report['dependency_approval'], 'not_granted')


class WheelControls(unittest.TestCase):
    def test_composite_expression_and_declared_missing_notice_survive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'logs').mkdir()
            wheel = root / 'demo-1-py3-none-any.whl'
            with zipfile.ZipFile(wheel, 'w') as archive:
                archive.writestr('demo/__init__.py', 'raise RuntimeError("must not import")')
                archive.writestr('demo.dist-info/licenses/LICENSE', b'abc')
            artifact = {'filename': wheel.name, 'downloaded_sha256': hashlib.sha256(wheel.read_bytes()).hexdigest(),
                        'wheel_metadata': {'License-Expression': ['MPL-2.0 AND (Apache-2.0 OR MIT)']},
                        'license_files': {'demo.dist-info/licenses/LICENSE': {
                            'sha256': 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'}},
                        'missing_declared_license_files': [], 'native_members': []}
            package = {'name': 'demo', 'purl': 'pkg:pypi/demo@1', 'artifacts': [artifact]}
            collection = API['Collection'](root, root)
            collection.wheels([package], root)
            self.assertEqual(collection.report['artifacts'][0]['license_expression'], ['MPL-2.0 AND (Apache-2.0 OR MIT)'])
            self.assertEqual(collection.report['notices'][0]['text'], 'abc')
            artifact['license_files'] = {}
            artifact['missing_declared_license_files'] = ['NOTICE']
            collection = API['Collection'](root, root)
            collection.wheels([package], root)
            self.assertEqual(collection.report['unresolved'], [{
                'id': 'missing-wheel-notice', 'artifact': 'pkg:pypi/demo@1', 'declared_missing': ['NOTICE']}])

    def test_altered_wheel_notice_digest_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wheel = root / 'demo.whl'
            with zipfile.ZipFile(wheel, 'w') as archive:
                archive.writestr('LICENSE', b'abd')
            artifact = {'filename': wheel.name, 'downloaded_sha256': hashlib.sha256(wheel.read_bytes()).hexdigest(),
                        'wheel_metadata': {}, 'license_files': {'LICENSE': {
                            'sha256': 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'}},
                        'missing_declared_license_files': [], 'native_members': []}
            collection = API['Collection'](root, root)
            with self.assertRaisesRegex(ValueError, 'notice hash'):
                collection.wheels([{'name': 'demo', 'purl': 'pkg:pypi/demo@1', 'artifacts': [artifact]}], root)
            self.assertEqual(collection.report['notices'], [])


class DebControls(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.archives, self.native, self.scratch = [self.root / n for n in ('archives', 'native', 'scratch')]
        for path in (self.archives, self.native, self.scratch, self.root / 'logs'):
            path.mkdir()
        binary = Path('/usr/bin/true').read_bytes()
        contents = {'usr/lib/demo/example': binary, 'usr/share/doc/demo/copyright': b'Synthetic notice'}
        for name, data in contents.items():
            path = self.native / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        def tar(files):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode='w:gz') as archive:
                for name, data in files.items():
                    item = tarfile.TarInfo(name)
                    item.size = len(data)
                    archive.addfile(item, io.BytesIO(data))
            return stream.getvalue()
        control = b'Package: demo\nVersion: 1\nArchitecture: amd64\nMaintainer: Synthetic\nDescription: Synthetic fixture\n'
        raw = b'!<arch>\n'
        for name, data in [('debian-binary', b'2.0\n'), ('control.tar.gz', tar({'control': control})), ('data.tar.gz', tar(contents))]:
            header = f'{name + "/":<16}{0:<12}{0:<6}{0:<6}{100644:<8}{len(data):<10}`\n'.encode()
            raw += header + data + (b'\n' if len(data) % 2 else b'')
        self.archive = self.archives / 'demo.deb'
        self.archive.write_bytes(raw)
        self.record = {'package': 'demo', 'version': '1', 'archive': 'demo.deb', 'bytes': len(raw),
                       'sha256': hashlib.sha256(raw).hexdigest()}
        self.collection = API['Collection'](self.root, self.scratch)

    def test_deb_bytes_notices_and_elf_are_linked_without_loading(self):
        self.collection.debs([self.record], self.archives, self.native)
        result = self.collection.report
        self.assertEqual(result['artifacts'][0]['identity'], 'deb:demo@1')
        self.assertEqual(result['native_members'][0]['member'], 'usr/lib/demo/example')
        self.assertEqual(result['native_members'][0]['needed'], ['libc.so.6'])
        self.assertEqual(result['native_members'][0]['extracted_member_verified'], True)
        self.assertEqual(result['notices'][0]['text'], 'Synthetic notice')

    def test_changed_archive_fails_before_tool_execution(self):
        with self.archive.open('ab') as file:
            file.write(b'changed')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.collection.debs([self.record], self.archives, self.native)
        self.assertEqual(self.collection.report['commands'], [])

    def test_changed_extracted_member_fails_before_readelf(self):
        (self.native / 'usr/lib/demo/example').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.collection.debs([self.record], self.archives, self.native)
        self.assertEqual([Path(c['argv'][0]).name for c in self.collection.report['commands']], ['dpkg-deb', 'dpkg-deb'])
        self.assertEqual(self.collection.report['native_members'], [])


if __name__ == '__main__':
    unittest.main()
