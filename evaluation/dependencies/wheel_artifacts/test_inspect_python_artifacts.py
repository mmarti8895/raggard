import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = Path(os.environ.get('ARTIFACT_COLLECTOR', Path(__file__).with_name('inspect_python_artifacts.py')))


class ArtifactCliTests(unittest.TestCase):
    def run_case(self, *, corrupt=False, name='sample', version='1.0', license_present=True, license_name='LICENSE', member='../escape', unsafe=False, invalid_record=False, missing_record=False, missing_wheel=False, wheel_version='1.0', wheel_tag='py3-none-any'):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory)
            shutil.copyfile(SCRIPT, root / 'inspect.py')
            (root / 'artifacts').mkdir()
            wheel = root / 'artifacts/sample-1.0-py3-none-any.whl'
            members = {
                'sample-1.0.dist-info/METADATA': f'Metadata-Version: 2.4\nName: {name}\nVersion: {version}\nLicense-Expression: MIT\nLicense-File: licenses/{license_name}\n'.encode(),
                'sample/__init__.py': b'raise RuntimeError("MUST NEVER IMPORT")\n',
            }
            if license_present:
                members['sample-1.0.dist-info/licenses/' + license_name] = b'Synthetic fixture license text.\n'
            if not missing_wheel:
                members['sample-1.0.dist-info/WHEEL'] = f'Wheel-Version: {wheel_version}\nGenerator: synthetic-test\nRoot-Is-Purelib: true\nTag: {wheel_tag}\n'.encode()
            if unsafe:
                members[member] = b'inert bytes'
            if not missing_record:
                record = io.StringIO()
                writer = csv.writer(record)
                for filename, content in members.items():
                    digest = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip('=')
                    writer.writerow((filename, 'sha256=' + digest, len(content)))
                writer.writerow(('sample-1.0.dist-info/RECORD', '', ''))
                members['sample-1.0.dist-info/RECORD'] = record.getvalue().encode()
            if invalid_record:
                members['sample-1.0.dist-info/RECORD'] = b'sample/__init__.py,sha256=AAAAAAAAAAAA,1\n'
            with zipfile.ZipFile(wheel, 'w') as archive:
                for filename, content in members.items():
                    archive.writestr(filename, content)
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            if corrupt:
                wheel.write_bytes(wheel.read_bytes() + b'tampered')
            metadata = {'info': {'name': 'sample', 'version': '1.0', 'requires_python': '>=3.12', 'license': 'MIT', 'requires_dist': []}, 'urls': [{'filename': wheel.name, 'url': 'https://files.pythonhosted.org/packages/synthetic/' + wheel.name, 'digests': {'sha256': digest}, 'yanked': False, 'upload_time_iso_8601': '2026-12-05T00:00:00Z'}]}
            (root / 'sample.json').write_text(json.dumps(metadata))
            result = subprocess.run([sys.executable, '-I', '-B', '-O', str(root / 'inspect.py')], capture_output=True, text=True, timeout=10, env={'PATH': '/usr/bin:/bin'})
            output = root / 'artifact-evidence.json'
            return result, json.loads(output.read_text()) if output.exists() else None

    def test_valid_artifact_positive_control_without_import(self):
        result, report = self.run_case()
        self.assertEqual(result.returncode, 0, result.stderr)
        packages = report if isinstance(report, list) else report['packages']
        self.assertEqual(packages[0]['name'], 'sample')
        self.assertEqual(packages[0]['version'], '1.0')
        self.assertEqual(packages[0]['artifacts'][0]['hash_matches'], True)
        self.assertEqual(packages[0]['artifacts'][0]['record_validation'], 'verified')

    def test_corrupt_bytes_rejected_even_with_optimization(self):
        result, report = self.run_case(corrupt=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_mismatched_package_name_rejected_even_with_optimization(self):
        result, report = self.run_case(name='other')
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_mismatched_version_rejected_even_with_optimization(self):
        result, report = self.run_case(version='2.0')
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_missing_license_evidence_stays_unresolved(self):
        result, report = self.run_case(license_present=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(report['status'], 'incomplete_license_evidence')
        self.assertEqual(report['packages'][0]['artifacts'][0]['license_evidence_status'], 'missing')
        self.assertEqual(report['production_approval'], 'not_granted')

    def test_archive_traversal_member_rejected(self):
        result, report = self.run_case(unsafe=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_declared_licence_spelling_is_collected(self):
        result, report = self.run_case(license_name='LICENCE')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(report['packages'][0]['artifacts'][0]['license_evidence_status'], 'present_unreviewed')

    def test_declared_license_path_is_collected_without_filename_heuristics(self):
        result, report = self.run_case(license_name='legal_terms.txt')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(report['packages'][0]['artifacts'][0]['license_files']['sample-1.0.dist-info/licenses/legal_terms.txt']['text'], 'Synthetic fixture license text.\n')

    def test_internal_record_mismatch_rejected(self):
        result, report = self.run_case(invalid_record=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_missing_record_rejected(self):
        result, report = self.run_case(missing_record=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_missing_wheel_metadata_rejected(self):
        result, report = self.run_case(missing_wheel=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_unsupported_wheel_version_rejected(self):
        result, report = self.run_case(wheel_version='2.0')
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)

    def test_wheel_tag_mismatch_rejected(self):
        result, report = self.run_case(wheel_tag='cp311-none-any')
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(report)


if __name__ == '__main__':
    unittest.main(verbosity=2)
