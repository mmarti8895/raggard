import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
resolution = Path('/home/mars/Desktop/projects/raggard/docs/phase0/dependency-results/resolution')
commands = [
    ('review-fix-red-reproduced', [sys.executable, '-B', str(base / 'test_inspect_python_artifacts.py')], {'ARTIFACT_COLLECTOR': str(base / 'pre-review-fix/inspect_python_artifacts.py')}),
    ('collector-final-red', [sys.executable, '-B', str(base / 'pre-review-fix/test_inspect_python_artifacts.py'), *['ArtifactCliTests.' + name for name in ['test_valid_artifact_positive_control_without_import', 'test_corrupt_bytes_rejected_even_with_optimization', 'test_mismatched_package_name_rejected_even_with_optimization', 'test_mismatched_version_rejected_even_with_optimization', 'test_missing_license_evidence_stays_unresolved', 'test_archive_traversal_member_rejected']]], {'ARTIFACT_COLLECTOR': str(base / 'legacy_inspect_artifacts.py')}),
    ('collector-final-green', [sys.executable, '-B', str(base / 'test_inspect_python_artifacts.py')], {}),
    ('inventory-reproduction', [sys.executable, '-I', '-B', '-O', str(base / 'inspect_python_artifacts.py'), '--metadata-dir', str(resolution / 'metadata'), '--wheel-dir', str(base / 'wheels'), '--selection', str(base / 'selected-wheels.json'), '--output', str(base / 'python-artifact-inventory-reproduction.json')], {}),
]
evidence = []
for label, command, additions in commands:
    result = subprocess.run(command, env={'PATH': '/usr/bin:/bin', **additions}, capture_output=True, text=True, timeout=30)
    log = base / 'logs' / (label + '.log')
    log.write_text(result.stdout + result.stderr)
    evidence.append({'label': label, 'command': command, 'environment': {'PATH': '/usr/bin:/bin', **additions}, 'exit_code': result.returncode, 'log': str(log.relative_to(base)), 'log_sha256': hashlib.sha256(log.read_bytes()).hexdigest()})
original = base / 'python-artifact-inventory.json'
reproduced = base / 'python-artifact-inventory-reproduction.json'
evidence.append({'label': 'deterministic-inventory-output', 'original_sha256': hashlib.sha256(original.read_bytes()).hexdigest(), 'reproduction_sha256': hashlib.sha256(reproduced.read_bytes()).hexdigest(), 'byte_identical': original.read_bytes() == reproduced.read_bytes()})
(base / 'verification-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
print(json.dumps(evidence, indent=2))
