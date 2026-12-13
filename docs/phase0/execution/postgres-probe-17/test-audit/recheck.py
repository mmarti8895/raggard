from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path('/tmp/raggard-pg-probe-17/test-audit')
WORKER = ROOT.parent / 'worker'
tests = (WORKER / 'test_index.py').read_bytes()
assert hashlib.sha256(tests).hexdigest() == sys.argv[1], 'Revised test hash changed'
results = {}
for name in ('baseline', 'allow_external_transitive_origin', 'skip_site_transitive_digest', 'accept_closed_socket'):
    directory = ROOT / 'recheck' / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'index.py').write_bytes((ROOT / name / 'index.py').read_bytes())
    (directory / 'test_index.py').write_bytes(tests)
    command = ['/usr/bin/python3.12', '-I', '-B', '-S', str(directory / 'test_index.py')]
    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
    (directory / 'run.log').write_text(completed.stdout + completed.stderr)
    results[name] = {'returncode': completed.returncode, 'summary': completed.stderr[-800:], 'command': command}
results['test_sha256'] = hashlib.sha256(tests).hexdigest()
(ROOT / 'recheck' / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
