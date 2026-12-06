from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess

repo = Path(__file__).resolve().parents[4]
out = Path(__file__).resolve().parent
prior = repo / 'docs/phase0/execution/resume-05'
result = {'task': '1.1', 'observed_at_utc': datetime.now(timezone.utc).isoformat()}
result['head'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
result['git_status'] = subprocess.check_output(['git', 'status', '--short'], cwd=repo, text=True)
approval = json.loads((repo / 'docs/phase0/execution/architecture-approval.json').read_text())
result['approval_snapshot_matches'] = hashlib.sha256((repo / approval['approved_snapshot']).read_bytes()).hexdigest() == approval['snapshot_sha256']
contracts = json.loads((prior / 'architecture-prerequisite.json').read_text())['files']
result['architecture_checks'] = [{'path': name, 'matches': hashlib.sha256((repo / name).read_bytes()).hexdigest() == row['expected']} for name, row in contracts.items()]
manifest_path = prior / 'handoff-manifest.json'
manifest = json.loads(manifest_path.read_text())
receipt = json.loads((prior / 'final-verification.json').read_text())
result['prior_manifest_hash_matches'] = hashlib.sha256(manifest_path.read_bytes()).hexdigest() == receipt['manifest_sha256']
result['snapshot_head'] = manifest['head']
result['snapshot_matches'] = 0
result['snapshot_differences'] = []
for row in manifest['entries']:
    path = repo / row['path']
    actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    if actual == row['sha256']:
        result['snapshot_matches'] += 1
    else:
        result['snapshot_differences'].append({'path': row['path'], 'expected': row['sha256'], 'actual': actual})
result['snapshot_total'] = len(manifest['entries'])
result['preserved_integrations'] = []
for name in ('native', 'postgres', 'cache', 'oauth-issuer'):
    record = json.loads((prior / name / 'integration.json').read_text())
    files = record['files']
    checks = [{'path': r['destination'], 'matches': hashlib.sha256((repo / r['destination']).read_bytes()).hexdigest() == r['sha256']} for r in files]
    result['preserved_integrations'].append({'name': name, 'files': len(checks), 'mismatches': [c for c in checks if not c['matches']]})
result['temporary_inputs'] = []
archives = json.loads((prior / 'native-disposition-06/retained-inspection.json').read_text())['archives']
bindings = json.loads((prior / 'sbom/artifact-bindings.json').read_text())
inputs = [(r['archive_path'], r['archive_sha256']) for r in archives]
inputs += [(str(Path('/tmp/raggard-resume-02/artifacts/wheels') / r['wheel']), r['sha256']) for r in bindings]
for name, expected in inputs:
    path = Path(name)
    result['temporary_inputs'].append({'path': name, 'expected': expected, 'exists': path.is_file(), 'matches': hashlib.sha256(path.read_bytes()).hexdigest() == expected if path.is_file() else False})
result['environment_presence_only'] = {name: Path(name).exists() for name in ('/tmp/raggard-resume-02/candidate-venv/bin/python', '/tmp/raggard-resume-02/native-root', '/tmp/raggard-execution/lead/store-fixed-venv/bin/python', '/tmp/raggard-execution/lead/mcp-venv/bin/python')}
result['environment_limit'] = 'Presence is not executable or installed-environment qualification. Revalidate the existing artifact guards before any future execution.'
result['source_oracle'] = 'Historical receipts retained unchanged. No candidate or product tests executed by this script.'
backlog = json.loads((repo / 'tasks/backlog.yaml').read_text())['tasks']
result['canonical_states'] = {r['id']: r['status'] for r in backlog if r['id'] in ('RG-GATE-ARCH', 'RG-P0-DEPS', 'RG-P0-PLATFORM', 'RG-P0-RUNTIME', 'RG-GATE-IMPLEMENT')}
(out / 'recovery.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'snapshot_matches': result['snapshot_matches'], 'snapshot_total': result['snapshot_total'], 'differences': result['snapshot_differences'], 'temporary_inputs': len(inputs), 'missing_inputs': sum(not r['exists'] for r in result['temporary_inputs']), 'input_hash_mismatches': sum(r['exists'] and not r['matches'] for r in result['temporary_inputs']), 'integrations': result['preserved_integrations'], 'environment_presence': result['environment_presence_only']}))
