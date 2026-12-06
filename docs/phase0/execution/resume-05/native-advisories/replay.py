"""Offline reproduction of this frozen research snapshot, not a security scanner."""
from pathlib import Path
import bz2, hashlib, json, subprocess, sys

ROOT = Path(__file__).resolve().parent
EXPECTED_COMPRESSED = '05989918204ee19d8d2805c56078003f668ea172386b1716e901238089da908d'
EXPECTED_XML = '614dd4f13014649af93e31204468cce2c1abac964d0a0611f434fce1287dd899'
XML_BYTES = 308359039
LIMIT = 512 * 1024 * 1024

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

compressed = ROOT / 'raw/noble.cve.oval.xml.bz2'
xml = ROOT / 'raw/noble.cve.oval.xml'
if sha(compressed) != EXPECTED_COMPRESSED:
    raise SystemExit('compressed feed hash mismatch')
if not xml.exists():
    count = 0
    with bz2.open(compressed, 'rb') as source, xml.open('xb') as target:
        while block := source.read(1024 * 1024):
            count += len(block)
            if count > LIMIT:
                raise SystemExit('expanded feed exceeds 512 MiB bound')
            target.write(block)
if xml.stat().st_size != XML_BYTES or sha(xml) != EXPECTED_XML:
    raise SystemExit('expanded feed size/hash mismatch')

expected_outputs = {name: sha(ROOT / name) for name in (
    'selected-predicates.json', 'package-advisories.json', 'version-comparisons.json')}
records = []
for script in ('extract_predicates.py', 'compare_predicates.py'):
    cmd = [sys.executable, script]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=90,
                       env={'PATH': '/usr/bin:/bin', 'LANG': 'C', 'LC_ALL': 'C'})
    if len(r.stdout) + len(r.stderr) > 1024 * 1024:
        raise SystemExit('research command output exceeds 1 MiB bound')
    rec = {'argv': cmd, 'exit_code': r.returncode, 'timeout_seconds': 90,
           'script_sha256': sha(ROOT / script)}
    for channel in ('stdout', 'stderr'):
        path = ROOT / 'logs' / (script + '.' + channel)
        path.write_bytes(getattr(r, channel))
        rec[channel] = {'path': str(path.relative_to(ROOT)), 'sha256': sha(path)}
    records.append(rec)
    if r.returncode != 0:
        raise SystemExit(f'{script} exited {r.returncode}')
checks = {name: {'before_sha256': before, 'after_sha256': sha(ROOT / name),
                 'identical': before == sha(ROOT / name)}
          for name, before in expected_outputs.items()}
result = {'compressed_sha256': sha(compressed), 'expanded_sha256': sha(xml),
          'expanded_bytes': xml.stat().st_size, 'expanded_limit_bytes': LIMIT,
          'commands': records, 'output_reproduction': checks,
          'pass': all(row['identical'] for row in checks.values())}
(ROOT / 'replay-result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'pass': result['pass'], 'commands': len(records),
                  'identical_outputs': sum(row['identical'] for row in checks.values())}))
raise SystemExit(0 if result['pass'] else 1)
