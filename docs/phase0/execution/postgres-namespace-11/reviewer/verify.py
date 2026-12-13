from pathlib import Path, PurePosixPath
from email.parser import BytesParser
import base64
import csv
import hashlib
import io
import json
import os
import re
import stat
import sys
import zipfile
from datetime import datetime, timezone

REPO = Path('/home/mars/Desktop/projects/raggard')
EVIDENCE = REPO / 'docs/phase0/execution/postgres-namespace-11'
BASE = REPO / 'docs/phase0/dependency-results'
ENV = Path('/tmp/raggard-pg-namespace-04/venv')
SITE = ENV / 'lib/python3.12/site-packages'
OUT = Path('/tmp/raggard-pg-namespace-11/reviewer')

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    m = path.lstat()
    assert stat.S_ISREG(m.st_mode) and m.st_size < 32 * 1024 * 1024, str(path)
    return path.read_bytes()

assessment = json.loads(read(EVIDENCE / 'assessment.json'))
snapshot = json.loads(read(EVIDENCE / 'installed-snapshot.json'))
closure = json.loads(read(EVIDENCE / 'closure.json'))
assert digest(read(EVIDENCE / 'assess.py')) == assessment['script_sha256']
assert digest(read(EVIDENCE / 'inspect_installed.py')) == snapshot['script_sha256']
for entry in assessment['host_packaging']['files']:
    assert digest(read(Path(entry['path']))) == entry['sha256']
sys.path.append('/usr/lib/python3/dist-packages')
import packaging
from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version
assert packaging.__version__ == '24.0'
assert Path(packaging.__file__) == Path('/usr/lib/python3/dist-packages/packaging/__init__.py')
selection_raw = read(BASE / 'wheel-artifacts/selected-wheels.json')
lock_raw = read(BASE / 'resolution/candidate.lock')
assert digest(selection_raw) == '1c33881201578c5d2a3c5168a89effe3086a44047198ec991c9d72bf41fce1e1'
assert digest(lock_raw) == '5e9033523951958d93cf0ba7bc02928e953410d054b0f14015f6de2f26e83b7b'
selection = json.loads(selection_raw)
selected = {canonicalize_name(p['name']): p for p in selection['packages']}
assert len(selected) == len(selection['packages']) == 71
locks = {}
for line in lock_raw.decode().replace('\\\n', ' ').splitlines():
    if not line.strip() or line.lstrip().startswith('#'):
        continue
    requirement, *hashes = line.split()
    name, version = requirement.split('==')
    name = canonicalize_name(name)
    assert name not in locks
    locks[name] = (version, {h.removeprefix('--hash=sha256:') for h in hashes})
metadata = {}
for name, item in selected.items():
    raw = read(BASE / 'resolution' / item['metadata_file'])
    assert digest(raw) == item['metadata_sha256']
    info = json.loads(raw)['info']
    assert canonicalize_name(info['name']) == name and info['version'] == item['version']
    assert locks[name][0] == item['version'] and item['sha256'] in locks[name][1]
    metadata[name] = info
environment = default_environment()
assert environment == assessment['marker_environment']
roots = {'langgraph-checkpoint-postgres', 'langgraph-checkpoint', 'psycopg', 'psycopg-pool'}
extras = {name: set() for name in roots}
while True:
    before = {name: set(values) for name, values in extras.items()}
    for name, contexts in before.items():
        info = metadata[name]
        assert Version(environment['python_full_version']) in SpecifierSet(info.get('requires_python') or '')
        for text in info.get('requires_dist') or []:
            req = Requirement(text)
            if req.marker and not any(req.marker.evaluate(environment | {'extra': x}) for x in contexts | {''}):
                continue
            target = canonicalize_name(req.name)
            assert req.url is None and target in selected
            assert Version(selected[target]['version']) in req.specifier
            extras.setdefault(target, set()).update(req.extras)
    if before == extras:
        break
assert [selected[n] for n in sorted(extras)] == closure
assert {n: sorted(e) for n, e in extras.items()} == assessment['extras']
assert len(closure) == 38

wheel_payloads = 0
transformations = []
records_checked = 0
for item in closure:
    raw = read(ENV.parent / 'wheels' / item['filename'])
    assert len(raw) == item['size'] and digest(raw) == item['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        metadata_name = next(n for n in names if n.endswith('.dist-info/METADATA'))
        distinfo = metadata_name.rsplit('/', 1)[0]
        md = BytesParser().parsebytes(z.read(metadata_name))
        assert canonicalize_name(md['Name']) == item['name'] and md['Version'] == item['version']
        info = metadata[item['name']]
        assert sorted(str(Requirement(x)) for x in md.get_all('Requires-Dist', [])) == sorted(str(Requirement(x)) for x in info.get('requires_dist') or [])
        assert str(SpecifierSet(md.get('Requires-Python') or '')) == str(SpecifierSet(info.get('requires_python') or ''))
        record_name = distinfo + '/RECORD'
        rows = list(csv.reader(io.StringIO(z.read(record_name).decode())))
        assert len(rows) == len({r[0] for r in rows})
        assert {r[0] for r in rows} == {m.filename for m in z.infolist() if not m.is_dir()}
        for name, hashed, size in rows:
            if name == record_name:
                assert not hashed and not size
                continue
            content = z.read(name)
            expected = 'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip('=')
            assert hashed == expected and size == str(len(content))
            parts = PurePosixPath(name).parts
            assert not PurePosixPath(name).is_absolute() and '..' not in parts
            if parts[0].endswith('.data'):
                assert item['name'] == 'jsonpointer' and parts[1:] == ('scripts', 'jsonpointer')
                assert content.startswith(b'#!python\n')
                expected_bytes = b'#!' + str(ENV / 'bin/python').encode() + b'\n' + content.split(b'\n', 1)[1]
                assert read(ENV / 'bin/jsonpointer') == expected_bytes
                transformations.append({'path': 'bin/jsonpointer', 'source_sha256': digest(content), 'installed_sha256': digest(expected_bytes), 'body_unchanged': True, 'executed': False})
            else:
                assert read(SITE / name) == content, name
                wheel_payloads += 1
        installed_rows = list(csv.reader(io.StringIO(read(SITE / record_name).decode())))
        assert len(installed_rows) == len({r[0] for r in installed_rows})
        for name, hashed, size in installed_rows:
            p = SITE / name
            assert p.resolve(strict=True).is_relative_to(ENV)
            body = read(p)
            if p == SITE / record_name:
                assert not hashed and not size
            else:
                assert hashed == 'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(body).digest()).decode().rstrip('=')
                assert size == str(len(body))
        records_checked += 1
assert wheel_payloads == 1566 and len(transformations) == 1

rows = {r['path']: r for r in snapshot['members']}
assert len(rows) == len(snapshot['members'])
observed = set()
for parent, directories, files in os.walk(ENV, followlinks=False):
    for name in directories + files:
        p = Path(parent) / name
        key = p.relative_to(ENV).as_posix()
        observed.add(key)
        row = rows[key]
        info = p.lstat()
        assert oct(stat.S_IMODE(info.st_mode)) == row['mode'] and info.st_uid == row['uid'] and info.st_gid == row['gid']
        assert info.st_size == row['bytes']
        if row['type'] == 'regular':
            assert stat.S_ISREG(info.st_mode) and digest(read(p)) == row['sha256']
        elif row['type'] == 'directory':
            assert stat.S_ISDIR(info.st_mode)
        else:
            assert row['type'] == 'symlink' and stat.S_ISLNK(info.st_mode) and os.readlink(p) == row['target']
assert observed == set(rows)
root = ENV.lstat()
assert stat.S_ISDIR(root.st_mode)
assert snapshot['environment_root'] == {'type': 'directory', 'mode': oct(stat.S_IMODE(root.st_mode)), 'uid': root.st_uid, 'gid': root.st_gid}
assert digest(read(Path('/usr/bin/python3.12'))) == '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
baseline = json.loads(Path('/tmp/raggard-pg-restore-09/baseline.json').read_text())
unchanged = {name: digest(read(REPO / name)) == expected for name, expected in baseline.items()}
assert all(unchanged.values())
result = {'observed_utc': datetime.now(timezone.utc).isoformat(), 'status': 'PASS_DATA_ONLY_PREREQUISITES',
          'metadata_records': len(metadata), 'closure_wheels': len(closure), 'closure_matches': True,
          'original_installed_wheel_members': wheel_payloads, 'script_transformations': transformations,
          'generated_records_consistent': records_checked, 'snapshot_members_match': len(rows),
          'snapshot_sha256': digest(read(EVIDENCE / 'installed-snapshot.json')), 'baseline_unchanged': unchanged,
          'trust': 'Pinned host interpreter, stdlib and pre-existing host packaging 24.0. No selected dependency imports or native loads.',
          'limitations': ['Generated metadata consistency is not executable authority', 'Entrypoint bodies and bootstrap remain non-executable under proposed policy', 'No namespace behavior or candidate entry verified', 'No complete advisory/license/dependency acceptance']}
(OUT / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
