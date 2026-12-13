#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
gpgv --status-fd 1 --keyring "$PWD/docs/phase0/execution/postgres-local-01/metadata/pgdg.gpg" \
  docs/phase0/execution/postgres-local-01/metadata/InRelease
python3 -I -B - <<'PY' | sha256sum --check --quiet
import json
from pathlib import Path
m = json.loads(Path('eval/manifests/postgresql-pgdg16-candidate.json').read_text())
records = m['authentication']['bindings'] + m['installation']['bindings'] + m['historical_bindings']
records += [m['installation']['files'], m['python']['lock']]
records += [{'path': p['archive_path'], 'sha256': p['sha256']} for p in m['packages']]
records += [{'path': str(Path(m['native_root']) / p['path']), 'sha256': p['sha256']}
            for p in json.loads(Path(m['installation']['files']['path']).read_text()) if 'sha256' in p]
for record in records:
    print(record['sha256'] + '  ' + record['path'])
PY
python3 -I -B - <<'PY'
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat

m = json.loads(Path('eval/manifests/postgresql-pgdg16-candidate.json').read_text())
root = Path(m['native_root'])
files = json.loads(Path(m['installation']['files']['path']).read_text())
actual = {str(p.relative_to(root)) for p in root.rglob('*') if not stat.S_ISDIR(p.lstat().st_mode)}
if actual != {p['path'] for p in files}:
    raise SystemExit('Installed member set differs')
for item in files:
    p = root / item['path']
    if 'symlink' in item:
        if not p.is_symlink() or os.readlink(p) != item['symlink']:
            raise SystemExit('Symlink differs: ' + item['path'])
    elif not stat.S_ISREG(p.lstat().st_mode):
        raise SystemExit('Regular member type differs: ' + item['path'])
    if not p.resolve().is_relative_to(root.resolve()):
        raise SystemExit('Member escapes root: ' + item['path'])
for directory, directories, names in os.walk(root, followlinks=False):
    for name in directories:
        if (Path(directory) / name).is_symlink():
            raise SystemExit('Unexpected directory symlink')
metadata = Path('docs/phase0/execution/postgres-local-01/metadata')
release = (metadata / 'InRelease').read_text()
for component in ('main', '16'):
    path = metadata / (component + '-Packages.gz')
    raw = path.read_bytes()
    entry = f"{hashlib.sha256(raw).hexdigest()} {len(raw):16d} {component}/binary-amd64/Packages.gz"
    entries = [' '.join(line.split()) for line in release.splitlines()]
    if ' '.join(entry.split()) not in entries:
        raise SystemExit('Index not bound by signed release')
    paragraphs = gzip.decompress(raw).decode().split('\n\n')
    for package in (p for p in m['packages'] if p['component'] == component):
        matches = []
        for paragraph in paragraphs:
            record = dict(line.split(': ', 1) for line in paragraph.splitlines()
                          if line and not line[0].isspace() and ': ' in line)
            if (record.get('Package'), record.get('Version'), record.get('Architecture')) == (
                    package['name'], package['version'], package['architecture']):
                matches.append(record)
        if len(matches) != 1:
            raise SystemExit('Package index identity missing or ambiguous')
        record = matches[0]
        if (record['Filename'], record['SHA256'], int(record['Size'])) != (
                package['repository_path'], package['sha256'], package['bytes']):
            raise SystemExit('Package index binding differs')
        if Path(package['archive_path']).stat().st_size != package['bytes']:
            raise SystemExit('Archive size differs')
print(json.dumps({'status': 'PASS', 'scope': 'Preparation snapshot consistency, not runtime qualification',
                  'packages': len(m['packages']), 'regular_files': sum('sha256' in p for p in files),
                  'symlinks': sum('symlink' in p for p in files),
                  'historical_bindings_unchanged': len(m['historical_bindings'])}, indent=2))
PY
