import ast
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tokenize

ROOT = Path('/tmp/raggard-resume-05/cache-review/corrected')
PREVIOUS = ROOT.parent
CHECKOUT = Path('/tmp/raggard-resume-05/cache')
SOURCE = CHECKOUT / 'evaluation/dependencies/cache_containment'
EVIDENCE = CHECKOUT / 'docs/phase0/execution/resume-05/cache'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(name, argv):
    result = subprocess.run(argv, capture_output=True, timeout=30,
                            env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'})
    for stream in ('stdout', 'stderr'):
        (ROOT / (name + '.' + stream)).write_bytes(getattr(result, stream))
    return {'name': name, 'argv': argv, 'exit_code': result.returncode,
            'stdout_sha256': sha(ROOT / (name + '.stdout')),
            'stderr_sha256': sha(ROOT / (name + '.stderr'))}


hashes = {p.name: sha(p) for p in SOURCE.iterdir() if p.is_file()}
result = {'source_hashes_before': hashes, 'commands': [], 'comments': [], 'mutations': []}
for label, flags in [('normal', []), ('optimized', ['-O'])]:
    result['commands'].append(run(label, ['/usr/bin/python3', '-I', '-B', *flags, str(SOURCE / 'test_qualification.py')]))

probe = (PREVIOUS / 'test_cli_exit_contract.py').read_text()
probe = probe.replace("ROOT = Path('/tmp/raggard-resume-05/cache-review')", "ROOT = Path('/tmp/raggard-resume-05/cache-review/corrected')")
probe = probe.replace("LAB = Path('/tmp/raggard-resume-05/cache-lab')", 'LAB = ROOT')
probe = probe.replace("(LAB / 'review-02-approved/boundary.stdout.log')", "Path('/tmp/raggard-resume-05/cache-lab/review-02-approved/boundary.stdout.log')")
(ROOT / 'test_original_exit_probe.py').write_text(probe)
result['commands'].append(run('original-exit-probe', ['/usr/bin/python3', '-I', '-B', str(ROOT / 'test_original_exit_probe.py')]))

source = (SOURCE / 'qualify.py').read_text()
mapping = 'return {"behavior_mismatch": 1, "setup_failure": 2}[case["outcome"]]'
assert source.count(mapping) == 1
for code in (1, 2):
    folder = ROOT / ('mutant-unconditional-' + str(code))
    folder.mkdir(exist_ok=False)
    (folder / 'qualify.py').write_text(source.replace(mapping, 'return ' + str(code)))
    (folder / 'test_qualification.py').write_bytes((SOURCE / 'test_qualification.py').read_bytes())
    receipt = run('mutant-unconditional-' + str(code), ['/usr/bin/python3', '-I', '-B', str(folder / 'test_qualification.py')])
    receipt['killed'] = receipt['exit_code'] == 1
    result['mutations'].append(receipt)

for name in ('qualify.py', 'worker.py', 'test_qualification.py'):
    text = (SOURCE / name).read_text()
    tree = ast.parse(text)
    comments = [t.start[0] for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.COMMENT]
    docs = [n.lineno for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(n)]
    result['comments'].append({'file': name, 'comments': comments, 'docstrings': docs})

manifest = json.loads((EVIDENCE / 'artifact-manifest.json').read_text())
result['manifest_sha256'] = sha(EVIDENCE / 'artifact-manifest.json')
result['artifact_checks'] = [{'path': x['path'], 'matches': sha(CHECKOUT / x['path']) == x['sha256']} for x in manifest['files']]
historical = json.loads((EVIDENCE / 'review-handoff-verification.json').read_text())
result['historical_checks'] = [{'path': x['path'], 'matches': sha(CHECKOUT / x['path']) == x['expected_sha256']} for x in historical['historical_evidence']]
result['worker_unchanged'] = (SOURCE / 'worker.py').read_bytes() == (PREVIOUS / 'frozen-source/worker.py').read_bytes()
reconstructed = source.replace(mapping, 'return 1')
reconstructed = reconstructed.replace('"launcher_wall_seconds": 25, "parent_wall_seconds": 30,\n                         "capture_raw_pipe_bytes": 131072, "capture_retained_utf8_text_bytes_max": 393216,\n                         "capture_text_decode_errors": "replace"', '"launcher_wall_seconds": 25, "parent_wall_seconds": 30, "capture_bytes": 131072')
result['reconstructed_previous_cli_sha256'] = hashlib.sha256(reconstructed.encode()).hexdigest()
result['reconstructs_original'] = reconstructed == (PREVIOUS / 'frozen-source/qualify.py').read_text()
result['source_hashes_after'] = {p.name: sha(p) for p in SOURCE.iterdir() if p.is_file()}
result['source_unchanged_during_review'] = result['source_hashes_before'] == result['source_hashes_after']
result['status'] = 'clean' if (all(x['exit_code'] == 0 for x in result['commands']) and all(x['killed'] for x in result['mutations']) and all(x['matches'] for x in result['artifact_checks'] + result['historical_checks']) and result['reconstructs_original'] and result['worker_unchanged'] and result['source_unchanged_during_review']) else 'findings'
(ROOT / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'command_exits': [x['exit_code'] for x in result['commands']], 'mutations_killed': [x['killed'] for x in result['mutations']], 'artifacts': len(result['artifact_checks']), 'historical_artifacts': len(result['historical_checks']), 'reconstructs_original': result['reconstructs_original'], 'comments': result['comments']}, indent=2))
