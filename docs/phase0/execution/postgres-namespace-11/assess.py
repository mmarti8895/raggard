"""Read-only namespace inputs assessment; writes receipts only beside this script."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from datetime import datetime, timezone

REPO = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-pg-namespace-11')
BASE = REPO / 'docs/phase0/dependency-results'
HOST = Path('/usr/lib/python3/dist-packages/packaging')
SELECTION_SHA = '1c33881201578c5d2a3c5168a89effe3086a44047198ec991c9d72bf41fce1e1'
LOCK_SHA = '5e9033523951958d93cf0ba7bc02928e953410d054b0f14015f6de2f26e83b7b'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verified(path, expected):
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError(f'Input hash mismatch: {path}')
    return raw

host_files = [{'path': str(p), 'sha256': sha(p)} for p in sorted(HOST.rglob('*.py'))]
sys.path.append(str(HOST.parent))
import packaging
from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version
from packaging.specifiers import SpecifierSet
if Path(packaging.__file__).parent != HOST or packaging.__version__ != '24.0':
    raise ValueError('Unexpected host packaging module')
selection_path = BASE / 'wheel-artifacts/selected-wheels.json'
selection = json.loads(verified(selection_path, SELECTION_SHA))
lock_path = BASE / 'resolution/candidate.lock'
lock_text = verified(lock_path, LOCK_SHA).decode().replace('\\\n', ' ')
if selection['lock_sha256'] != LOCK_SHA:
    raise ValueError('Selection/lock binding mismatch')
selected = {canonicalize_name(p['name']): p for p in selection['packages']}
if len(selected) != len(selection['packages']):
    raise ValueError('Duplicate selected names')
lock = {}
for line in lock_text.splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    match = re.fullmatch(r'([A-Za-z0-9_.-]+)==([^ ]+)\s+((?:--hash=sha256:[0-9a-f]{64}\s*)+)', line)
    if not match:
        raise ValueError(f'Unsupported lock line: {line}')
    name = canonicalize_name(match[1])
    if name in lock:
        raise ValueError('Duplicate lock name')
    lock[name] = {'version': match[2], 'hashes': re.findall(r'sha256:([0-9a-f]{64})', match[3])}
metadata = {}
metadata_receipts = []
for name, record in selected.items():
    path = BASE / 'resolution' / record['metadata_file']
    raw = verified(path, record['metadata_sha256'])
    info = json.loads(raw)['info']
    if canonicalize_name(info['name']) != name or info['version'] != record['version']:
        raise ValueError(f'Metadata identity mismatch: {name}')
    if lock[name]['version'] != record['version'] or record['sha256'] not in lock[name]['hashes']:
        raise ValueError(f'Selection outside lock: {name}')
    metadata[name] = info
    metadata_receipts.append({'name': name, 'path': str(path), 'sha256': record['metadata_sha256'], 'verified': True})
env = default_environment()
if env['implementation_name'] != 'cpython' or env['python_version'] != '3.12' or env['sys_platform'] != 'linux' or env['platform_machine'] != 'x86_64':
    raise ValueError('Host does not match declared target')
roots = ['langgraph-checkpoint-postgres', 'langgraph-checkpoint', 'psycopg', 'psycopg-pool']
extras = {name: set() for name in roots}
queue = list(roots)
processed = {}
edges = {}
while queue:
    name = queue.pop(0)
    contexts = {''} | extras[name]
    if processed.get(name) == contexts:
        continue
    processed[name] = set(contexts)
    info = metadata[name]
    if info.get('requires_python') and Version(env['python_full_version']) not in SpecifierSet(info['requires_python']):
        raise ValueError(f'Python constraint failure: {name}')
    for text in info.get('requires_dist') or []:
        req = Requirement(text)
        decisions = {extra: req.marker is None or req.marker.evaluate(env | {'extra': extra}) for extra in sorted(contexts)}
        active = any(decisions.values())
        edges[(name, text)] = {'from': name, 'requirement': text, 'contexts': decisions, 'active': active}
        if not active:
            continue
        target = canonicalize_name(req.name)
        if req.url is not None or target not in selected:
            raise ValueError(f'Unselected active requirement: {name}: {text}')
        if Version(selected[target]['version']) not in req.specifier:
            raise ValueError(f'Locked version outside requirement: {name}: {text}')
        previous = extras.get(target)
        proposed = set(req.extras)
        if previous is None:
            extras[target] = proposed
            queue.append(target)
        elif not proposed.issubset(previous):
            previous.update(proposed)
            queue.append(target)
closure = [selected[name] for name in sorted(extras)]
search_command = ['rg','--files','--hidden','--no-ignore','/tmp',str(REPO/'.local'),'/var/cache/apt/archives','-g','*.whl']
search = subprocess.run(search_command, capture_output=True, text=True, timeout=45)
(OUT/'wheel-search.stdout').write_text(search.stdout)
(OUT/'wheel-search.stderr').write_text(search.stderr)
by_filename = {p['filename']: p for p in closure}
found = []
for text in sorted(set(search.stdout.splitlines())):
    path = Path(text)
    if path.name not in by_filename:
        continue
    expected = by_filename[path.name]
    mode = path.lstat().st_mode
    regular = stat.S_ISREG(mode)
    size = path.lstat().st_size
    digest = sha(path) if regular and size <= 32*1024*1024 else None
    found.append({'path': text, 'name': expected['name'], 'regular': regular, 'bytes': size,
                  'sha256': digest, 'matches': regular and size == expected['size'] and digest == expected['sha256']})
old = Path('/tmp/raggard-pg-namespace-04')
old_files = [{'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in sorted(old.iterdir()) if p.is_file()]
old_selection = json.loads((old/'selection.json').read_text())
old_match = old_selection == closure
old_comparison = json.loads((old/'installed-comparison.json').read_text())
repo_search = subprocess.run(['rg','-n','raggard-pg-namespace-04|namespace-04','docs','evaluation','eval','tasks','--glob','*.md','--glob','*.json','--glob','*.yaml','--glob','*.tsv'],cwd=REPO,capture_output=True,text=True,timeout=30)
(OUT/'repo-search.stdout').write_text(repo_search.stdout)
(OUT/'repo-search.stderr').write_text(repo_search.stderr)
result = {
 'task_id':'RG-P0-PG-NAMESPACE-11','observed_utc':datetime.now(timezone.utc).isoformat(),
 'scope':'Authenticated retained metadata traversal and read-only wheel inventory; no resolver/install/import/runtime acceptance',
 'script_sha256':sha(Path(__file__)),
 'trust':'Host interpreter, stdlib and pre-existing system packaging 24.0 trusted; no selected wheel executed',
 'host_packaging':{'version':packaging.__version__,'root':str(HOST),'files':host_files},
 'selection':{'path':str(selection_path),'sha256':SELECTION_SHA,'verified':True},
 'lock':{'path':str(lock_path),'sha256':LOCK_SHA,'verified':True},
 'metadata':metadata_receipts,'marker_environment':env,'roots':roots,
 'closure_count':len(closure),'extras':{k:sorted(v) for k,v in sorted(extras.items())},
 'closure':closure,'requirements':list(edges.values()),
 'search':{'command':search_command,'exit_code':search.returncode,'stderr_file':'wheel-search.stderr','scope_limitation':'Unreadable directories recorded; not an exhaustive filesystem search'},
 'wheels':found,
 'namespace04':{'files':old_files,'selection_equals_derived_closure':old_match,
 'wheel_count':len([r for r in found if Path(r['path']).parent==old/'wheels']),
 'matching_wheel_count':len([r for r in found if Path(r['path']).parent==old/'wheels' and r['matches']]),
 'installed_comparison':old_comparison,
 'acceptance':'Existing installation logs are historical unaccepted evidence, not a verified current environment',
 'repo_references':{'command':repo_search.args,'exit_code':repo_search.returncode,'stdout_file':'repo-search.stdout','stderr_file':'repo-search.stderr'}},
 'status':'PASS_METADATA_AND_RETAINED_WHEELS_ONLY' if len(closure)==38 and old_match and len([r for r in found if Path(r['path']).parent==old/'wheels' and r['matches']])==38 else 'INCONSISTENCY',
 'limitations':['No dependency wheel executed or imported','No downloads/installations','Installed environment not reverified','No candidate namespace/server run','No license/advisory/dependency acceptance','Repository state unchanged']}
(OUT/'assessment.json').write_text(json.dumps(result,indent=2)+'\n')
(OUT/'closure.json').write_text(json.dumps(closure,indent=2)+'\n')
print(json.dumps({'status':result['status'],'closure_count':len(closure),'metadata_verified':len(metadata_receipts),'namespace04':{k:result['namespace04'][k] for k in ['selection_equals_derived_closure','wheel_count','matching_wheel_count']},'repo_search_exit':repo_search.returncode,'receipt':str(OUT/'assessment.json')},indent=2))
