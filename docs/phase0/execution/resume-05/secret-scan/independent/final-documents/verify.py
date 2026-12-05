"""Verify exactly one final-document candidate without emitting its value."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-resume-05/secret-triage/final-documents')
SCAN = ROOT / 'docs/phase0/execution/resume-05/secret-scan'
SNAPSHOT = Path('/tmp/raggard-resume-05/final-document-scan')
sha = lambda raw: hashlib.sha256(raw).hexdigest()

findings_raw = (SCAN / 'final-document-findings.json').read_bytes()
run_raw = (SCAN / 'final-document-run.json').read_bytes()
findings, run = json.loads(findings_raw), json.loads(run_raw)
assert len(findings) == run['finding_count'] == 1
assert run['exit_code'] == 1 and run['files_scanned'] == len(run['entries']) == 50
finding = findings[0]
assert finding['RuleID'] == 'generic-api-key'
assert finding['Secret'] == 'REDACTED' and 'REDACTED' in finding['Match']
path = Path(finding['File'])
relative = path.relative_to(SNAPSHOT)
assert str(relative) == 'docs/phase0/execution/resume-05/external-head-change.json'
assert not path.is_symlink()
raw = path.read_bytes()
line = raw.decode().splitlines()[finding['StartLine'] - 1]
match = re.fullmatch(r'\s*"(current_oauth_source_sha256)"\s*:\s*"([0-9a-f]{64})",?\s*', line)
assert match is not None, 'Unexpected candidate context; contents withheld'
key, expected = match.groups()
data = json.loads(raw)
assert data[key] == expected
entry = [item for item in run['entries'] if item['path'] == str(relative)]
assert len(entry) == 1 and entry[0]['sha256'] == sha(raw) and entry[0]['bytes'] == len(raw)
subject = 'evaluation/oauth/oauth_eval.py'
commit = data['observed_head']
assert re.fullmatch(r'[0-9a-f]{40}', commit)
git_argv = ['git', 'show', commit + ':' + subject]
git_run = subprocess.run(git_argv, cwd=ROOT,
                         env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}, capture_output=True)
assert git_run.returncode == 0, 'Historical artifact unavailable; output withheld'
subject_raw = git_run.stdout
assert sha(subject_raw) == expected, 'Artifact digest does not match; candidate withheld'
current_raw = (ROOT / relative).read_bytes()
current_data = json.loads(current_raw)
assert current_data[key] == expected and current_data['observed_head'] == commit
prior_path = OUT.parent / 'new-history/report.json'
prior_raw = prior_path.read_bytes()
prior = json.loads(prior_raw)
bindings = [row for row in prior['results'] if row['file'] == str(relative)]
assert len(bindings) == 1
binding = bindings[0]
assert binding['classification'] == 'false_positive'
assert binding['current_file_sha256'] == sha(raw)
assert binding['evidence']['subject_commit'] == commit
assert binding['evidence']['subject_sha256'] == sha(subject_raw)
report = {
    'task': 'RG-P0-SECRET-TRIAGE-05-FINAL-DOCUMENTS',
    'observed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'requirement_refs': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024', 'SECURITY.md credential isolation and no suppression'],
    'dependencies': ['Final 50-document redacted scan and input manifest', 'Committed historical OAuth evaluator source', 'Completed new-history triage'],
    'scope': 'Exactly one reported occurrence in the frozen final-document scan; no new scan or prior-occurrence rerun.',
    'non_goals': ['Main-tree edits', 'Scanner suppression', 'Credential/auth-registry or raw-transcript access', 'Network calls', 'Universal absence claim'],
    'acceptance_criteria': ['Candidate bound to scanned bytes and stated source provenance', 'Actual historical artifact digest equality', 'No candidate value emitted'],
    'input_findings_sha256': sha(findings_raw), 'input_run_sha256': sha(run_raw),
    'retained_scan': {'files': run['files_scanned'], 'candidates': run['finding_count'], 'exit_code': run['exit_code'], 'argv': run['argv'], 'scope': run['scope'], 'excluded_prefixes': run['excluded_prefixes']},
    'counts': {'false_positive': 1, 'real_secret': 0, 'unresolved': 0},
    'results': [{
        'file': str(relative), 'scan_snapshot_file': str(path), 'line': finding['StartLine'],
        'rule': finding['RuleID'], 'classification': 'false_positive',
        'file_sha256': sha(raw), 'file_bytes': len(raw),
        'evidence': {
            'kind': 'artifact_digest', 'manifest_key': key,
            'context': 'Historical head-change receipt records the evaluator SHA-256 at its explicitly named observed commit.',
            'snapshot_matches_scan_manifest_hash_and_size': True,
            'subject': subject, 'subject_commit': commit, 'subject_sha256': sha(subject_raw),
            'digest_matches_actual_historical_blob': True, 'git_read_argv': git_argv, 'git_read_exit_code': git_run.returncode,
            'snapshot_identical_to_current_document': raw == current_raw,
            'current_document_sha256': sha(current_raw), 'current_candidate_and_commit_fields_match': True,
            'prior_evidence_file': str(prior_path), 'prior_evidence_sha256': sha(prior_raw),
            'prior_current_document_binding_identical_to_this_snapshot': True,
        },
    }],
    'coverage_accounting': {'prior_complete_occurrences': 76, 'additional_final_document_occurrences': 1,
                           'total_classified_occurrences_across_passes': 77, 'unique_value_claim': False},
    'limitations': 'Bounded triage of one reported occurrence, with supplied 50-file scan coverage recorded rather than repeated. Separately scanned exclusions and prior passes retain their own evidence. No universal absence claim.',
    'changes': 'Only temporary report/probe files under /tmp/raggard-resume-05/secret-triage/final-documents.',
}
(OUT / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps({'counts': report['counts'], 'snapshot_identical_to_current_document': raw == current_raw,
                  'coverage_accounting': report['coverage_accounting']}))
