"""Classify only new commit candidates and bind the two new scoped scans."""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import re
import subprocess
import zipfile

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-resume-05/secret-triage/new-history')
PRIOR = OUT.parent
SCAN = ROOT / 'docs/phase0/execution/resume-05/secret-scan'
OLD = '4e725ba1c66f5a74ae130f4824e75618d2efc582'
NEW = '8037ca71f1037986d15f3457a653ba58e91eecdd'
sha = lambda data: hashlib.sha256(data).hexdigest()
READS = {}


def read(path):
    path = Path(path)
    raw = path.read_bytes()
    READS[str(path)] = sha(raw)
    return raw


def git(*args):
    result = subprocess.run(['git', *args], cwd=ROOT,
                            env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}, capture_output=True)
    if result.returncode:
        raise RuntimeError('Git verification failed; output withheld')
    return result.stdout


def blob(commit, path):
    raw = git('show', commit + ':' + path)
    READS['git:' + commit + ':' + path] = sha(raw)
    return raw


prior_reports = [json.loads(read(PRIOR / 'report.json')), json.loads(read(PRIOR / 'issuer-review-report.json'))]
prior_rows = [row for report in prior_reports for row in report['results']]


def previous_binding(name, raw, line):
    aliases = {name}
    prefix = 'docs/phase0/execution/resume-05/oauth-issuer-review/'
    if name.startswith(prefix):
        aliases.add(name.removeprefix(prefix))
    prefix = 'docs/phase0/execution/resume-05/oauth-issuer/'
    if name.startswith(prefix):
        aliases.add('/tmp/raggard-resume-05/oauth/' + name)
    rows = [x for x in prior_rows if x['file'] in aliases and x['line'] == line and x['file_sha256'] == sha(raw)]
    return [{'scope': row['scope'], 'file': row['file'], 'line': row['line'],
             'file_sha256': row['file_sha256'], 'classification': row['classification']} for row in rows]


def matching_key_values(data, key):
    values = []
    if isinstance(data, dict):
        for name, value in data.items():
            if name == key:
                values.append(value)
            values.extend(matching_key_values(value, key))
    elif isinstance(data, list):
        for value in data:
            values.extend(matching_key_values(value, key))
    return values


findings_raw = read(SCAN / 'new-history-findings.json')
findings = json.loads(findings_raw)
run_raw = read(SCAN / 'new-history-run.json')
run = json.loads(run_raw)
assert len(findings) == 19
assert run['from_head'] == OLD and run['to_head'] == NEW
assert '--log-opts=' + OLD + '..' + NEW in run['argv']
assert int(git('rev-list', '--count', OLD + '..' + NEW)) == 1
results = []
for index, finding in enumerate(findings):
    name, commit, line_number = finding['File'], finding['Commit'], finding['StartLine']
    assert commit == NEW and finding['RuleID'] == 'generic-api-key'
    assert finding['Secret'] == 'REDACTED' and 'REDACTED' in finding['Match']
    raw = blob(commit, name)
    line = raw.decode().splitlines()[line_number - 1]
    match = re.fullmatch(r'\s*"([^"]+)"\s*:\s*"([0-9a-f]{64})",?\s*', line)
    assert match is not None, 'Unexpected candidate context; withheld'
    key, expected = match.groups()
    data = json.loads(raw)
    reused = previous_binding(name, raw, line_number)
    evidence = {}
    if key.startswith('dspy/'):
        wheel = Path('/tmp/raggard-resume-02/artifacts/wheels/dspy-3.5.0-py3-none-any.whl')
        wheel_raw = read(wheel)
        with zipfile.ZipFile(wheel) as archive:
            member_raw = archive.read(key)
        installed = Path('/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages') / key
        installed_raw = read(installed)
        evidence = {
            'kind': 'source_member_digest', 'member': key, 'wheel': str(wheel),
            'wheel_sha256': sha(wheel_raw), 'wheel_identity_matches_committed_manifest': sha(wheel_raw) == data['dspy']['wheel_sha256'],
            'wheel_member_sha256': sha(member_raw), 'digest_matches_wheel_member': sha(member_raw) == expected,
            'installed_file': str(installed), 'installed_file_sha256': sha(installed_raw),
            'digest_matches_installed_file': sha(installed_raw) == expected,
        }
        verified = all(evidence[k] for k in ('wheel_identity_matches_committed_manifest', 'digest_matches_wheel_member', 'digest_matches_installed_file'))
    else:
        subject_commit = commit
        if name.endswith('/external-head-change.json'):
            assert key == 'current_oauth_source_sha256'
            subject, subject_commit = 'evaluation/oauth/oauth_eval.py', data['observed_head']
        elif '/oauth-issuer-review/' in name:
            subject = str(Path(name).parent / key)
        elif name.endswith('/oauth-issuer/task.json'):
            subject = key if key.startswith('evaluation/') else str(Path(name).parent / key)
        else:
            raise RuntimeError('Unknown artifact binding; candidate withheld')
        target_raw = blob(subject_commit, subject)
        verified = sha(target_raw) == expected
        evidence = {
            'kind': 'artifact_digest', 'manifest_key': key, 'subject': subject,
            'subject_commit': subject_commit, 'subject_sha256': sha(target_raw),
            'digest_matches_committed_subject': verified,
        }
    current_raw = read(ROOT / name)
    current_data = json.loads(current_raw)
    results.append({
        'scope': 'new_local_history', 'index': index, 'file': name, 'line': line_number,
        'rule': finding['RuleID'], 'commit': commit, 'file_sha256': sha(raw),
        'classification': 'false_positive' if verified else 'unresolved', 'evidence': evidence,
        'prior_matching_classification_bindings': reused,
        'historical_blob_matches_current_file': raw == current_raw,
        'current_file_sha256': sha(current_raw),
        'candidate_json_field_matches_current_file': matching_key_values(current_data, key) == [expected],
        'current_changed_top_level_keys': sorted(k for k in data.keys() | current_data.keys() if data.get(k) != current_data.get(k)),
    })

scans = []
scanned_paths = {}
for label in ('dependency-live', 'cache-live'):
    receipt_raw = read(OUT / (label + '-run.json'))
    receipt = json.loads(receipt_raw)
    scan_findings_raw = read(OUT / (label + '-findings.json'))
    scan_findings = json.loads(scan_findings_raw)
    assert receipt['exit_code'] == 0 and scan_findings == [], 'Unexpected scoped scan findings'
    file_bindings = []
    for rel, expected in receipt['files_sha256'].items():
        path = ROOT / receipt['scope'] / rel
        assert path.is_file() and not path.is_symlink()
        raw = read(path)
        assert sha(raw) == expected, 'Scanned bytes changed'
        relative = str(path.relative_to(ROOT))
        scanned_paths[relative] = (sha(raw), len(raw))
        file_bindings.append({'file': relative, 'sha256': sha(raw), 'bytes': len(raw)})
    scans.append({'label': label, 'exit_code': receipt['exit_code'], 'findings': 0,
                  'files': len(file_bindings), 'file_bindings': file_bindings,
                  'run_receipt_sha256': sha(receipt_raw), 'findings_sha256': sha(scan_findings_raw)})

retention_path = ROOT / 'docs/phase0/execution/resume-05/review-live-evidence-retention.json'
retention_raw = read(retention_path)
retention = json.loads(retention_raw)
retention_bindings = []
for record in retention['files']:
    path = Path(record['retained'])
    relative = str(path.relative_to(ROOT)) if path.is_absolute() else str(path)
    actual = scanned_paths.get(relative)
    matches = actual == (record['sha256'], record['bytes'])
    retention_bindings.append({'retained': relative, 'matches_scanned_bytes_and_size': matches})
assert len(scanned_paths) == 70 and len(retention_bindings) == 70
assert all(row['matches_scanned_bytes_and_size'] for row in retention_bindings), 'Retention mapping differs'

report = {
    'task': 'RG-P0-SECRET-TRIAGE-05-NEW-HISTORY',
    'observed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'requirement_refs': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024', 'SECURITY.md credential isolation and no suppression'],
    'dependencies': ['Prior 57-occurrence triage', 'New-commit redacted scanner report', '70-file retention mapping'],
    'scope': '19 committed occurrences in one new local commit and two named retained-live-evidence directories only.',
    'non_goals': ['Old49 rescan', 'Browser/auth registry/transcript access', 'Network calls', 'Main-tree edits', 'Scanner suppression', 'Universal absence claim'],
    'acceptance_criteria': ['Each committed candidate verified against exact blob and artifact bytes', 'All70 retained files bound to scoped scans', 'No candidate values disclosed'],
    'from_head': OLD, 'to_head': NEW, 'new_commit_count': 1,
    'input_findings_sha256': sha(findings_raw), 'input_run_sha256': sha(run_raw),
    'counts': {name: sum(row['classification'] == name for row in results) for name in ('false_positive', 'real_secret', 'unresolved')},
    'categories': dict(collections.Counter(row['evidence']['kind'] for row in results)),
    'all_new_candidate_files_match_prior_verified_bytes': all(row['prior_matching_classification_bindings'] for row in results),
    'all_new_candidate_blobs_match_current_files': all(row['historical_blob_matches_current_file'] for row in results),
    'all_candidate_json_fields_match_current_files': all(row['candidate_json_field_matches_current_file'] for row in results),
    'results': results, 'scoped_scans': scans,
    'retention_mapping_sha256': sha(retention_raw), 'retention_mapping_checks': retention_bindings,
    'coverage_accounting': {'prior_classified_occurrences': 57, 'additional_committed_occurrences': 19,
                           'additional_scoped_scan_candidates': 0, 'total_classified_occurrences_across_passes': 76,
                           'unique_value_claim': False},
    'limitations': 'One local commit range and two retained synthetic-evidence directories. Earlier classifications remain separate evidence. No full rescan, remote fetch or universal absence claim.',
    'changes': 'Reports/probes only under /tmp/raggard-resume-05/secret-triage/new-history.',
}
(OUT / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
(OUT / 'read-manifest.json').write_text(json.dumps(READS, indent=2, sort_keys=True) + '\n')
print(json.dumps({k: report[k] for k in ('counts', 'categories', 'all_new_candidate_files_match_prior_verified_bytes', 'all_new_candidate_blobs_match_current_files', 'all_candidate_json_fields_match_current_files', 'coverage_accounting')}))
assert report['counts'] == {'false_positive': 19, 'real_secret': 0, 'unresolved': 0}
assert report['all_new_candidate_files_match_prior_verified_bytes']
assert report['all_candidate_json_fields_match_current_files']
