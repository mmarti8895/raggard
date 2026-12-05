import ast
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path('/tmp/raggard-resume-05/cache-review')
SRC = ROOT / 'frozen-source'
CHECKOUT = Path('/tmp/raggard-resume-05/cache')
EVIDENCE = CHECKOUT / 'docs/phase0/execution/resume-05/cache'
LAB = Path('/tmp/raggard-resume-05/cache-lab')

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def run(name, argv):
    started = time.monotonic()
    result = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=45,
                            env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'})
    for stream in ('stdout', 'stderr'):
        (ROOT / (name + '.' + stream)).write_bytes(getattr(result, stream))
    return {'name': name, 'argv': argv, 'exit_code': result.returncode,
            'elapsed_seconds': round(time.monotonic() - started, 3),
            'stdout_sha256': digest(ROOT / (name + '.stdout')),
            'stderr_sha256': digest(ROOT / (name + '.stderr'))}

results = {'source_hashes': {p.name: digest(p) for p in SRC.iterdir() if p.is_file()}, 'commands': []}
for name, flags in [('unit-normal', []), ('unit-optimized', ['-O'])]:
    results['commands'].append(run(name, ['/usr/bin/python3', '-I', '-B', *flags, str(SRC / 'test_qualification.py')]))

mutations = [
    ('remove-cache-positive-control', 'if case.get("permitted_control", {}).get("primitive_roundtrip") !=', 'if False and case.get("permitted_control", {}).get("primitive_roundtrip") !='),
    ('invert-execution-expectation', 'storage, executes = expected', 'storage, executes = expected\n    executes = not executes'),
    ('ignore-storage-tamper', 'if effect.get("storage") != storage or effect.get("mode") != 4 or effect.get("tampered_rows") != 1:', 'if False:'),
    ('ignore-boundary-positive-control', 'if any(control.get(key) != value for key, value in expected_control.items()):', 'if False:'),
    ('ignore-namespace-identity', 'if not namespaces.get(name) or not parent_namespaces.get(name) or namespaces[name] == parent_namespaces[name]:', 'if False:'),
    ('ignore-readonly-boundary', 'if effect.get("write_errors") != {"/fixture/write-probe": 30, "/root-write-probe": 30}:', 'if False:'),
    ('ignore-capabilities', 'if status.get("NoNewPrivs") != "1" or any(status.get(name) != "0000000000000000" for name in ("CapEff", "CapPrm", "CapBnd", "CapAmb")):', 'if False:'),
    ('ignore-rlimits', 'if not isinstance(bounds, list) or len(bounds) != 2 or any(type(x) is not int or not 0 < x <= ceiling for x in bounds):', 'if False:'),
    ('weaken-capture-ceiling', 'remaining = 131072 - sum(map(len, output.values()))', 'remaining = 2097152 - sum(map(len, output.values()))'),
    ('invert-uncovered-preliminary-exit', 'return 1\n                else:', 'return 2\n                else:'),
]
results['mutations'] = []
original = (SRC / 'qualify.py').read_text()
for name, old, new in mutations:
    if original.count(old) != 1:
        raise RuntimeError('Mutation has ambiguous anchor: ' + name)
    folder = ROOT / 'mutations' / name
    folder.mkdir(parents=True, exist_ok=False)
    (folder / 'qualify.py').write_text(original.replace(old, new))
    (folder / 'test_qualification.py').write_bytes((SRC / 'test_qualification.py').read_bytes())
    receipt = run('mutant-' + name, ['/usr/bin/python3', '-I', '-B', str(folder / 'test_qualification.py')])
    receipt['killed'] = receipt['exit_code'] != 0
    receipt['mutation'] = {'old': old, 'new': new}
    results['mutations'].append(receipt)

results['artifact_checks'] = []
manifest = json.loads((EVIDENCE / 'artifact-manifest.json').read_text())
for artifact in manifest['files']:
    p = CHECKOUT / artifact['path']
    results['artifact_checks'].append({'path': artifact['path'], 'sha256': digest(p),
                                      'matches_manifest': digest(p) == artifact['sha256']})
results['replays'] = []
for dirname in ('review-01-sandbox', 'review-02-approved'):
    p = LAB / dirname / 'evidence.json'
    report = json.loads(p.read_text())
    item = {'path': str(p), 'sha256': digest(p), 'status': report['status'],
            'case_outcomes': {c['case_id']: c['outcome'] for c in report['cases']},
            'script_hashes_match': report['scripts'] == results['source_hashes'],
            'setup_failure': report.get('setup_failure'), 'processes': []}
    for process in report['processes']:
        item['processes'].append({'exit_code': process['exit_code'], 'capture_failure': process['capture_failure'],
                                  'elapsed_seconds': process['elapsed_seconds'],
                                  **{stream + '_matches': digest(p.parent / process[stream + '_path']) == process[stream + '_sha256'] for stream in ('stdout', 'stderr')}})
    results['replays'].append(item)

tree = ast.parse((SRC / 'test_qualification.py').read_text())
results['test_audit'] = {'tests': [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')],
                         'assertion_free_tests': [], 'source_grep_tests': [], 'suppressed': [], 'retirement_candidates': []}
(ROOT / 'audit-results.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({'unit_exit_codes': [r['exit_code'] for r in results['commands']],
                  'mutants_killed': sum(r['killed'] for r in results['mutations']),
                  'mutants_total': len(results['mutations']),
                  'artifact_checks': len(results['artifact_checks']),
                  'all_artifacts_match': all(x['matches_manifest'] for x in results['artifact_checks']),
                  'replay_statuses': [x['status'] for x in results['replays']]}, indent=2))
