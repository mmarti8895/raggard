import hashlib
import json
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
checks = [
    ('source-license-f3-red-reproduced', [sys.executable, '-B', str(base / 'test_sqlite_vec_license_evidence.py')], {'PATH': '/usr/bin:/bin', 'LICENSE_VERIFIER': str(base / 'pre-review-fix/verify_sqlite_vec_license_evidence.py')}),
    ('source-license-f3-green', [sys.executable, '-B', str(base / 'test_sqlite_vec_license_evidence.py')], {'PATH': '/usr/bin:/bin'}),
    ('source-license-verification', [sys.executable, '-I', '-B', '-O', str(base / 'verify_sqlite_vec_license_evidence.py')], {'PATH': '/usr/bin:/bin'}),
]
results = []
for name, command, environment in checks:
    result = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=30)
    log = base / 'logs' / (name + '.log')
    log.write_text(result.stdout + result.stderr)
    results.append({'name': name, 'command': command, 'environment': environment, 'exit_code': result.returncode, 'log': str(log.relative_to(base)), 'log_sha256': hashlib.sha256(log.read_bytes()).hexdigest()})
report = {'task_id': 'RG-P0-DEPS-LICENSES-03', 'requirements': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024'], 'review_finding': 'RG-P0-DEPS-REVIEW-02-F3', 'scope': 'Exact source-license completeness and byte binding. Not distribution approval.', 'results': results, 'candidate_code_executed': False, 'source_license_evidence_sha256': hashlib.sha256((base / 'sqlite-vec-license-evidence.json').read_bytes()).hexdigest()}
(base / 'verification-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
