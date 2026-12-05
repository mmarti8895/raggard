"""Check the three local-history findings using committed bytes without exposing candidate values."""

import ast
import base64
import hashlib
import hmac
import json
from pathlib import Path
import re
import subprocess


root = Path('/home/mars/Desktop/projects/raggard')
output = Path('/tmp/raggard-resume-02/secret-triage')
findings = json.loads(Path('/tmp/raggard-resume-02/gitleaks-git.json').read_text())
run_record = json.loads(Path('/tmp/raggard-resume-02/gitleaks-git-run.json').read_text())
if len(findings) != 3 or '--log-opts=--all' not in run_record['argv']:
    raise RuntimeError('Unexpected local-history scan scope')


def blob(commit, path):
    return subprocess.run(['git', 'show', commit + ':' + path], cwd=root,
                          env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'},
                          check=True, capture_output=True).stdout


results = []
for finding in findings:
    raw = blob(finding['Commit'], finding['File'])
    data = json.loads(raw)
    evidence = {'committed_blob_identical_to_verified_worktree_file': raw == (root / finding['File']).read_bytes()}
    if finding['RuleID'] == 'generic-api-key':
        line = raw.decode().splitlines()[finding['StartLine'] - 1]
        match = re.match(r'\s*"([^"]+)"\s*:\s*"([0-9a-f]{64})"', line)
        if match is None:
            raise RuntimeError('Historical finding is not a SHA-256 entry')
        member, expected = match.groups()
        subject = member if finding['File'] == 'docs/phase0/artifact-manifest.json' else 'docs/phase0/dependency-results/dependencies/' + member
        verified = hashlib.sha256(blob(finding['Commit'], subject)).hexdigest() == expected
        evidence.update(kind='SHA-256 manifest entry', subject_at_same_commit=subject,
                        digest_matches_committed_subject=verified)
    elif finding['RuleID'] == 'jwt':
        description = data['info']['description']
        tokens = re.findall(r'eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', description)
        if len(tokens) != 1:
            raise RuntimeError('Unexpected documentation-token count')
        token = tokens[0]
        example = None
        for line in description.splitlines():
            if 'jwt.encode(' in line:
                tree = ast.parse(line.strip().removeprefix('>>> ').strip())
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'encode':
                        example = (ast.literal_eval(node.args[0]), ast.literal_eval(node.args[1]),
                                   next(ast.literal_eval(k.value) for k in node.keywords if k.arg == 'algorithm'))
        if example is None:
            raise RuntimeError('Missing committed public encoding example')
        payload, key, algorithm = example
        parts = token.split('.')
        decode = lambda value: base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))
        signature = hmac.new(key.encode() if isinstance(key, str) else key,
                             '.'.join(parts[:2]).encode(), hashlib.sha256).digest()
        hmac_verified = hmac.compare_digest(signature, decode(parts[2]))
        payload_verified = json.loads(decode(parts[1])) == payload
        algorithm_verified = algorithm == 'HS256' and json.loads(decode(parts[0])).get('alg') == algorithm
        verified = hmac_verified and payload_verified and algorithm_verified
        evidence.update(kind='Public PyJWT example retained in committed metadata',
                        offline_hmac_matches_documented_key_literal=hmac_verified,
                        payload_matches_documented_example=payload_verified,
                        algorithm_matches_example=algorithm_verified)
    else:
        verified = False
        evidence['reason'] = 'Unexpected rule'
    results.append({'rule': finding['RuleID'], 'file': finding['File'], 'line': finding['StartLine'],
                    'commit': finding['Commit'], 'fingerprint': finding['Fingerprint'],
                    'classification': 'false_positive' if verified else 'unresolved', 'evidence': evidence})

report = {'task': 'RG-P0-SECRET-TRIAGE-02', 'scope': 'Three findings from all local Git refs; no remote fetch',
          'scan_exit_code': run_record['exit_code'], 'scan_command': run_record['argv'],
          'retained_scan_reports_two_commits': '2 commits scanned' in run_record['stderr'],
          'counts': {status: sum(row['classification'] == status for row in results)
                     for status in ['real_secret', 'unresolved', 'false_positive']}, 'results': results,
          'limitations': 'Classifies only the reported findings. Does not establish absence of secrets in unscanned remote-only history.'}
(output / 'history-report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps(report['counts']))
