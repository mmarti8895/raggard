import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parent
SCRIPT = Path(os.environ.get('LICENSE_VERIFIER', BASE / 'verify_sqlite_vec_license_evidence.py'))
WHEEL_NAME = 'sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl'


class SourceLicenseCliTests(unittest.TestCase):
    def run_case(self, mutation=None):
        with tempfile.TemporaryDirectory(dir=BASE) as temporary:
            root = Path(temporary)
            evidence = root / 'licenses'
            evidence.mkdir()
            (root / 'artifacts/wheels').mkdir(parents=True)
            shutil.copyfile(BASE.parent / 'artifacts/wheels' / WHEEL_NAME, root / 'artifacts/wheels' / WHEEL_NAME)
            shutil.copyfile(SCRIPT, evidence / 'verify.py')
            for name in ('tag-ref.json', 'commit.json', 'resolved-source-tree.json', 'release.json', 'source-evidence.json', 'checksums.txt', 'sqlite-dist-manifest.json', 'sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz'):
                shutil.copyfile(BASE / name, evidence / name)
            shutil.copytree(BASE / 'source', evidence / 'source')
            manifest_path = evidence / 'source-evidence.json'
            manifest = json.loads(manifest_path.read_text())
            if mutation:
                mutation(evidence, manifest)
            manifest_path.write_text(json.dumps(manifest))
            result = subprocess.run([sys.executable, '-I', '-B', '-O', str(evidence / 'verify.py')], env={'PATH': '/usr/bin:/bin'}, capture_output=True, text=True, timeout=15)
            report_path = evidence / 'sqlite-vec-license-evidence.json'
            return result, json.loads(report_path.read_text()) if report_path.exists() else None

    def rejected(self, mutation):
        result, report = self.run_case(mutation)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIsNone(report)

    def test_valid_exact_evidence_positive(self):
        result, report = self.run_case()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(report['status'], 'source_license_evidence_recovered_distribution_unreviewed')
        self.assertEqual(sorted(item['source_path'] for item in report['source_licenses']), ['LICENSE-APACHE', 'LICENSE-MIT'])
        self.assertTrue(report['native_binary']['matches_exact_release_payload'])
        self.assertEqual(report['distribution_approval'], 'not_granted')
        self.assertEqual(report['wheel_notice_deficiency'], 'unchanged')

    def omit(self, names):
        def mutate(root, manifest):
            manifest['files'] = [item for item in manifest['files'] if item['source_path'] not in names]
            for name in names:
                (root / 'source' / name).unlink()
        return mutate

    def test_omitted_mit_entry_and_file_rejected(self):
        self.rejected(self.omit({'LICENSE-MIT'}))

    def test_omitted_apache_entry_and_file_rejected(self):
        self.rejected(self.omit({'LICENSE-APACHE'}))

    def test_omitted_both_license_entries_and_files_rejected(self):
        self.rejected(self.omit({'LICENSE-MIT', 'LICENSE-APACHE'}))

    def test_missing_mit_file_rejected(self):
        self.rejected(lambda root, manifest: (root / 'source/LICENSE-MIT').unlink())

    def test_missing_apache_file_rejected(self):
        self.rejected(lambda root, manifest: (root / 'source/LICENSE-APACHE').unlink())

    def test_wrong_source_path_rejected(self):
        self.rejected(lambda root, manifest: manifest['files'][0].update(source_path='LICENSE-UNKNOWN'))

    def test_wrong_local_path_rejected(self):
        def mutate(root, manifest):
            shutil.copyfile(root / 'source/LICENSE-MIT', root / 'alternate.txt')
            manifest['files'][0]['local_path'] = 'alternate.txt'
        self.rejected(mutate)

    def test_wrong_sha256_rejected(self):
        self.rejected(lambda root, manifest: manifest['files'][0].update(sha256='0' * 64))

    def test_wrong_git_blob_rejected(self):
        self.rejected(lambda root, manifest: manifest['files'][0].update(git_blob_sha1='0' * 40))

    def test_duplicate_required_entry_rejected(self):
        self.rejected(lambda root, manifest: manifest['files'].append(dict(manifest['files'][0])))

    def test_altered_license_with_matching_untrusted_hashes_rejected(self):
        def mutate(root, manifest):
            raw = b'Synthetic changed license bytes.\n'
            (root / 'source/LICENSE-MIT').write_bytes(raw)
            item = manifest['files'][0]
            item['sha256'] = hashlib.sha256(raw).hexdigest()
            item['git_blob_sha1'] = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
            item['bytes'] = len(raw)
            tree_path = root / 'resolved-source-tree.json'
            tree = json.loads(tree_path.read_text())
            next(row for row in tree['tree'] if row['path'] == 'LICENSE-MIT')['sha'] = item['git_blob_sha1']
            tree_path.write_text(json.dumps(tree))
        self.rejected(mutate)


if __name__ == '__main__':
    unittest.main(verbosity=2)
