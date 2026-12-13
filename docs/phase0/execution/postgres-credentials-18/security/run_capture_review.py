import hashlib
import json
from pathlib import Path
import subprocess

root = Path('/tmp/raggard-pg-credentials-18/security')
worker = root.parent / 'worker'
source = (worker / 'qualify.py').read_text()
test = (worker / 'test_qualify_credentials.py').read_bytes()
assert hashlib.sha256(source.encode()).hexdigest() == '83c5a97829943d7b5538280f64c729d4157598708ebca4bb792b1936ca715740'
assert hashlib.sha256(test).hexdigest() == 'fbbb1a6c9aee933334434d6c1a462267958eaa18f9f4fa5dcae76af8c70d35ef'
cases = {
    'fixed': source,
    'normal_missing': source.replace(', password="raggard-synthetic-only"', ''),
    'normal_empty': source.replace('password="raggard-synthetic-only"', 'password=""'),
    'stalled_missing': source.replace(' password=raggard-synthetic-only', ''),
    'stalled_empty': source.replace(' password=raggard-synthetic-only', ' password='),
}
records = []
for name, content in cases.items():
    destination = root / name
    destination.mkdir()
    (destination / 'qualify.py').write_text(content)
    (destination / 'test_qualify_credentials.py').write_bytes(test)
    command = ['/usr/bin/python3.12', '-I', '-B', '-S', str(destination / 'test_qualify_credentials.py')]
    completed = subprocess.run(command, env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'}, capture_output=True, timeout=20)
    (destination / 'stdout.log').write_bytes(completed.stdout)
    (destination / 'stderr.log').write_bytes(completed.stderr)
    passed = completed.returncode == 0 if name == 'fixed' else completed.returncode != 0 and b'FAILED (failures=' in completed.stderr
    records.append({'case':name,'command':command,'exit_code':completed.returncode,'expected_outcome':passed,'source_sha256':hashlib.sha256(content.encode()).hexdigest(),'stdout_sha256':hashlib.sha256(completed.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(completed.stderr).hexdigest()})
    assert passed, name
(root / 'capture-results.json').write_text(json.dumps({'status':'passed','records':records,'scope':'Independent isolated stdlib-only synthetic construction captures; no native/selected execution or credential lookup prevention claim.'},indent=2)+'\n')
print(json.dumps(records,indent=2))
