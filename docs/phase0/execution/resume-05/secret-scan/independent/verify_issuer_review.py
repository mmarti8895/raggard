"""Verify only the five additional, redacted issuer-review digest findings."""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import re

OUT = Path('/tmp/raggard-resume-05/secret-triage')
SNAPSHOT = OUT / 'issuer-review-scan-input'
MAIN = Path('/home/mars/Desktop/projects/raggard')
INTEGRATED = MAIN / 'docs/phase0/execution/resume-05/oauth-issuer-review'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
findings_raw = (OUT / 'issuer-review-findings.json').read_bytes()
findings = json.loads(findings_raw)
assert len(findings) == 5, 'Unexpected finding count'
results = []
for index, finding in enumerate(findings):
    path = Path(finding['File'])
    raw = path.read_bytes()
    line = raw.decode().splitlines()[finding['StartLine'] - 1]
    match = re.fullmatch(r'\s*"([^"]+)"\s*:\s*"([0-9a-f]{64})",?\s*', line)
    assert match is not None, 'Unexpected candidate context; withheld'
    key, expected = match.groups()
    subject = SNAPSHOT / key
    target_raw = subject.read_bytes()
    integrated = INTEGRATED / key
    verified = sha(target_raw) == expected
    results.append({
        'scope': 'issuer_review', 'index': index, 'rule': finding['RuleID'],
        'file': str(path.relative_to(SNAPSHOT)), 'line': finding['StartLine'],
        'file_sha256': sha(raw), 'classification': 'false_positive' if verified else 'unresolved',
        'evidence': {
            'kind': 'artifact_digest', 'subject': key, 'subject_sha256': sha(target_raw),
            'digest_matches_subject': verified,
            'integrated_manifest_file': str(INTEGRATED / path.relative_to(SNAPSHOT)),
            'integrated_manifest_identical': (INTEGRATED / path.relative_to(SNAPSHOT)).read_bytes() == raw,
            'integrated_subject_file': str(integrated),
            'integrated_subject_identical': integrated.read_bytes() == target_raw,
        },
    })
scan_receipt = json.loads((OUT / 'issuer-review-run.json').read_text())
bindings = []
for rel, expected in scan_receipt['files_sha256'].items():
    main = INTEGRATED / rel
    matches = main.is_file() and sha(main.read_bytes()) == expected
    bindings.append({'file': rel, 'sha256': expected, 'integrated_copy_matches': matches})
issuer_source = Path('/tmp/raggard-resume-05/oauth-issuer-review/candidate/oauth_eval.py')
source_raw = issuer_source.read_bytes()
source_integrated = MAIN / 'evaluation/oauth/oauth_eval.py'
evidence_bindings = []
evidence_scan = json.loads((OUT / 'issuer-evidence-run.json').read_text())
for rel, expected in evidence_scan['source_files'].items():
    main = MAIN / 'docs/phase0/execution/resume-05/oauth-issuer' / rel
    evidence_bindings.append({'file': str(main.relative_to(MAIN)), 'sha256': expected,
                              'integrated_copy_matches': main.is_file() and sha(main.read_bytes()) == expected})
report = {
    'task': 'RG-P0-SECRET-TRIAGE-05-INDEPENDENT',
    'observed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'input_findings_sha256': sha(findings_raw),
    'counts': dict(collections.Counter(x['classification'] for x in results)),
    'results': results, 'scanned_review_files': bindings,
    'all_scanned_review_files_match_integrated_copy': all(x['integrated_copy_matches'] for x in bindings),
    'issuer_source_sha256': sha(source_raw),
    'issuer_source_matches_main': source_integrated.read_bytes() == source_raw,
    'issuer_evidence_integrated_bindings': evidence_bindings,
    'all_scanned_issuer_evidence_matches_integrated_copy': all(x['integrated_copy_matches'] for x in evidence_bindings),
    'scope': 'Frozen 69-file issuer review snapshot, omitting gstack-state, pycache, symlinks and transcript paths. No broad repository/history rescan.',
}
(OUT / 'issuer-review-report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps({k: report[k] for k in ('counts', 'all_scanned_review_files_match_integrated_copy', 'issuer_source_sha256', 'issuer_source_matches_main', 'all_scanned_issuer_evidence_matches_integrated_copy')}))
assert report['counts'] == {'false_positive': 5}, 'Unresolved review findings'
assert report['all_scanned_review_files_match_integrated_copy'], 'Review integration differs'
assert report['issuer_source_matches_main'], 'Source integration differs'
assert report['all_scanned_issuer_evidence_matches_integrated_copy'], 'Evidence integration differs'
