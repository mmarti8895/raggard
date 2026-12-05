"""Independent offline finding classification. Candidate values never leave memory."""
import ast
import base64
import collections
import datetime
import hashlib
import hmac
import json
import re
import subprocess
import uuid
import zipfile
from pathlib import Path

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-resume-05/secret-triage')
SCAN = ROOT / 'docs/phase0/execution/resume-05/secret-scan'
WHEELS = Path('/tmp/raggard-resume-02/artifacts/wheels')
INSTALLED = Path('/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages')
ISSUER = Path('/tmp/raggard-resume-05/oauth')
ENV = {'PATH': '/usr/local/bin:/usr/bin:/bin', 'LANG': 'C.UTF-8'}
READS = {}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    path = Path(path)
    raw = path.read_bytes()
    READS[str(path)] = sha(raw)
    return raw


def git(*args):
    run = subprocess.run(['git', *args], cwd=ROOT, env=ENV, capture_output=True)
    if run.returncode:
        raise RuntimeError('Git read failed; contents withheld')
    return run.stdout


def blob(commit, path):
    raw = git('show', commit + ':' + path)
    READS['git:' + commit + ':' + path] = sha(raw)
    return raw


def source(finding):
    if finding.get('Commit'):
        return blob(finding['Commit'], finding['File'])
    path = Path(finding['File'])
    return read(path if path.is_absolute() else ROOT / path)


def target_bytes(path, commit=None):
    return blob(commit, path) if commit else read(ROOT / path)


def json_digest_entry(line):
    match = re.fullmatch(r'\s*"([^"]+)"\s*:\s*"([0-9a-f]{64})",?\s*', line)
    if match is None:
        raise ValueError('Not exactly one JSON SHA-256 entry')
    return match.groups()


def verify_digest(finding, raw, line, scope):
    member, expected = json_digest_entry(line)
    name, commit = finding['File'], finding.get('Commit') or None
    if member.startswith('dspy/'):
        manifest = json.loads(raw)
        wheel = WHEELS / 'dspy-3.5.0-py3-none-any.whl'
        wheel_raw = read(wheel)
        with zipfile.ZipFile(wheel) as archive:
            member_raw = archive.read(member)
        installed = INSTALLED / member
        installed_raw = read(installed)
        evidence = {
            'kind': 'source_member_digest', 'member': member, 'wheel': str(wheel),
            'wheel_sha256': sha(wheel_raw),
            'wheel_identity_matches_manifest': sha(wheel_raw) == manifest['dspy']['wheel_sha256'],
            'wheel_member_sha256': sha(member_raw),
            'installed_file': str(installed), 'installed_file_sha256': sha(installed_raw),
            'digest_matches_wheel_member': sha(member_raw) == expected,
            'digest_matches_installed_file': sha(installed_raw) == expected,
        }
        verified = all(evidence[k] for k in (
            'wheel_identity_matches_manifest', 'digest_matches_wheel_member', 'digest_matches_installed_file'))
        return verified, evidence
    if scope == 'issuer_evidence':
        subject = ISSUER / member if member.startswith('evaluation/') else Path(name).parent / member
        subject_raw = read(subject)
        return sha(subject_raw) == expected, {
            'kind': 'artifact_digest', 'subject': str(subject),
            'subject_sha256': sha(subject_raw), 'digest_matches_subject': sha(subject_raw) == expected,
        }
    if name == 'docs/phase0/artifact-manifest.json':
        subject = member
    elif name.endswith('/dependencies/specialist-summary.json'):
        subject = 'docs/phase0/dependency-results/dependencies/' + member
    elif name == 'docs/phase0/execution/oauth-04/implementation/task.json':
        subject = 'docs/phase0/execution/oauth-04/review/verified/' + member
    elif name.endswith('/oauth-diagnostics/review/initial-hashes.json'):
        subject = str(Path(name).parent / member)
    elif name.endswith('/oauth-diagnostics/review/final-hashes.json'):
        subject = str(Path(name).parent / 'candidate-final' / member)
    elif name.endswith('/oauth-diagnostics/task.json'):
        subject = 'docs/phase0/execution/resume-05/oauth-diagnostics/review/candidate-final/' + member.removeprefix('evaluation/oauth/')
    elif name.endswith('/external-head-change.json') and member == 'current_oauth_source_sha256':
        subject = 'evaluation/oauth/oauth_eval.py'
        commit = json.loads(raw)['observed_head']
    else:
        raise ValueError('Unrecognized artifact binding')
    subject_raw = target_bytes(subject, commit)
    return sha(subject_raw) == expected, {
        'kind': 'artifact_digest', 'manifest_key': member, 'subject': subject,
        'subject_commit': commit, 'subject_sha256': sha(subject_raw),
        'digest_matches_subject': sha(subject_raw) == expected,
    }


def decode_part(value):
    return base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))


def verify_public_example(raw):
    data = json.loads(raw)
    description = data['info']['description']
    candidates = re.findall(r'eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', description)
    if len(candidates) != 1:
        raise ValueError('Unexpected public-example candidate count')
    candidate = candidates[0]
    examples = []
    for line in description.splitlines():
        if 'jwt.encode(' not in line:
            continue
        tree = ast.parse(line.strip().removeprefix('>>> ').strip())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'encode':
                examples.append((ast.literal_eval(node.args[0]), ast.literal_eval(node.args[1]),
                                 next(ast.literal_eval(k.value) for k in node.keywords if k.arg == 'algorithm')))
    if len(examples) != 1:
        raise ValueError('Unexpected public encode-example count')
    payload, key, algorithm = examples[0]
    parts = candidate.split('.')
    signature = hmac.new(key.encode() if isinstance(key, str) else key,
                         '.'.join(parts[:2]).encode(), hashlib.sha256).digest()
    wheel = WHEELS / 'pyjwt-2.15.1-py3-none-any.whl'
    wheel_raw = read(wheel)
    with zipfile.ZipFile(wheel) as archive:
        member = 'pyjwt-2.15.1.dist-info/METADATA'
        metadata = archive.read(member)
    distributions = [x for x in data['urls'] if x['filename'] == wheel.name]
    evidence = {
        'kind': 'public_documentation_example', 'wheel': str(wheel), 'wheel_sha256': sha(wheel_raw),
        'wheel_member': member, 'wheel_member_sha256': sha(metadata),
        'wheel_identity_matches_package_metadata': len(distributions) == 1 and distributions[0]['digests']['sha256'] == sha(wheel_raw),
        'identical_example_in_wheel_metadata': candidate.encode() in metadata,
        'identical_full_description_in_wheel_metadata': description.strip().encode() in metadata,
        'offline_signature_matches_public_key_literal': hmac.compare_digest(signature, decode_part(parts[2])),
        'payload_matches_public_encode_example': json.loads(decode_part(parts[1])) == payload,
        'algorithm_matches_public_encode_example': algorithm == 'HS256' and json.loads(decode_part(parts[0])).get('alg') == algorithm,
        'network_or_token_use': False,
    }
    checks = [v for k, v in evidence.items() if isinstance(v, bool) and k != 'network_or_token_use']
    return all(checks), evidence


def eligible(path):
    p = Path(path)
    return not any(part in {'.git', '.aws', '.codex', '.agents', '__pycache__'} for part in p.parts) and 'transcript' not in str(p).lower()


def marker_occurrences(marker, commit):
    if commit:
        paths = git('ls-tree', '-rz', '--name-only', commit).decode().split('\0')
    else:
        paths = git('ls-files', '-co', '--exclude-standard', '-z').decode().split('\0')
    matches = []
    inspected = []
    for path in sorted(set(paths)):
        if not path or not eligible(path):
            continue
        if not commit and (not (ROOT / path).is_file() or (ROOT / path).is_symlink()):
            continue
        raw = blob(commit, path) if commit else read(ROOT / path)
        inspected.append(path)
        if marker.encode() in raw:
            for line, content in enumerate(raw.splitlines(), 1):
                if marker.encode() in content:
                    matches.append({'file': path, 'line': line, 'file_sha256': sha(raw)})
    return inspected, matches


def verify_review_marker(raw, line, finding):
    match = re.fullmatch(r'Review token supplied by lead: `([a-f0-9-]+)`\.', line)
    if match is None or uuid.UUID(match.group(1)).version != 4:
        raise ValueError('Not the documented review marker')
    marker = match.group(1)
    inspected, occurrences = marker_occurrences(marker, finding.get('Commit') or None)
    allowed = finding['File']
    report_only = all(x['file'] == allowed for x in occurrences)
    oauth_raw = target_bytes('evaluation/oauth/oauth_eval.py', finding.get('Commit') or None)
    source_tree = ast.parse(oauth_raw)
    constants = [n.value for n in ast.walk(source_tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    evidence = {
        'kind': 'review_correlation_marker', 'uuid_version': 4,
        'context': 'Lead-supplied identifier in the final adversarial review report',
        'searched_file_count': len(inspected),
        'searched_path_list_sha256': sha('\n'.join(inspected).encode()),
        'occurrences': occurrences, 'occurrences_only_in_review_report': report_only,
        'absent_from_evaluator_source': marker.encode() not in oauth_raw,
        'review_report_not_named_by_evaluator_constants': not any('final-report.md' in x or 'review token' in x.lower() for x in constants),
        'evaluator_source_sha256': sha(oauth_raw),
        'protocol_review': 'Evaluator creates state/nonce/PKCE with secrets.token_urlsafe; callback state comparison and validated token response supply authentication. The review marker is not an input to those paths.',
        'excluded': ['.git internals', '.aws', '.codex', '.agents', '__pycache__', 'paths containing transcript', 'symlink targets'],
    }
    return report_only and evidence['absent_from_evaluator_source'] and evidence['review_report_not_named_by_evaluator_constants'], evidence


def classify(scope, finding, index):
    raw = source(finding)
    line = raw.decode().splitlines()[finding['StartLine'] - 1]
    item = {
        'scope': scope, 'index': index, 'file': finding['File'], 'line': finding['StartLine'],
        'rule': finding['RuleID'], 'commit': finding.get('Commit') or None,
        'fingerprint': finding['Fingerprint'], 'file_sha256': sha(raw),
    }
    try:
        if finding['RuleID'] == 'jwt':
            verified, evidence = verify_public_example(raw)
        elif line.startswith('Review token supplied by lead:'):
            verified, evidence = verify_review_marker(raw, line, finding)
        elif finding['RuleID'] == 'generic-api-key':
            verified, evidence = verify_digest(finding, raw, line, scope)
        else:
            verified, evidence = False, {'reason': 'Unsupported rule'}
        item.update(classification='false_positive' if verified else 'unresolved', evidence=evidence)
    except Exception as error:
        item.update(classification='unresolved', evidence={'error_type': type(error).__name__, 'reason': 'Verification failed; potentially sensitive details withheld'})
    if finding.get('Commit'):
        item['historical_blob_matches_current_file'] = raw == read(ROOT / finding['File'])
    return item


head = git('rev-parse', 'HEAD').decode().strip()
assert head == '4e725ba1c66f5a74ae130f4824e75618d2efc582', 'Expected HEAD changed'
results = []
input_bindings = {}
for scope, path, expected_count in (
    ('working_integrated', SCAN / 'working-integrated-findings.json', 30),
    ('local_history', SCAN / 'history-findings.json', 19),
    ('issuer_evidence', OUT / 'issuer-evidence-findings.json', 3),
):
    raw = read(path)
    findings = json.loads(raw)
    assert len(findings) == expected_count, 'Finding-set size changed'
    input_bindings[str(path)] = sha(raw)
    results.extend(classify(scope, finding, index) for index, finding in enumerate(findings))

counts = {scope: dict(collections.Counter(x['classification'] for x in results if x['scope'] == scope))
          for scope in ('working_integrated', 'local_history', 'issuer_evidence')}
report = {
    'task': 'RG-P0-SECRET-TRIAGE-05-INDEPENDENT',
    'observed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'git_head': head,
    'requirements': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024', 'SECURITY.md credential isolation and no suppression'],
    'dependencies': ['Retained redacted worktree and local-history scans', 'Exact retained DSPy/PyJWT wheels and installed source'],
    'scope': 'Classify 30 retained integrated-worktree, 19 retained local-history, and 3 additional issuer-evidence findings; scoped issuer source scan had zero findings.',
    'non_goals': ['Repository edits', 'Scanner suppression', 'Provider or network calls', 'Browser/auth-registry/transcript access', 'Universal secret absence claim'],
    'acceptance_criteria': ['Each reported occurrence bound to source bytes and proof', 'No candidate values emitted', 'Unproven occurrences remain unresolved'],
    'input_findings_sha256': input_bindings,
    'counts': counts, 'total_counts': {name: sum(x['classification'] == name for x in results) for name in ('false_positive', 'real_secret', 'unresolved')},
    'category_counts': dict(collections.Counter(x['evidence'].get('kind', 'unresolved') for x in results)),
    'results': results,
    'limitations': 'Finding triage and named scoped scans only. Default scanner rules and available local history have bounded coverage; ignored files, remote-only history, user auth state and transcripts were not inspected. No universal absence or account validity claim.',
    'changes': 'Only temporary independent triage script/reports under /tmp/raggard-resume-05/secret-triage.',
}
(OUT / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
(OUT / 'read-manifest.json').write_text(json.dumps(READS, indent=2, sort_keys=True) + '\n')
print(json.dumps({'counts': counts, 'total_counts': report['total_counts'], 'category_counts': report['category_counts']}))
for row in results:
    if row['classification'] != 'false_positive':
        print(json.dumps({k: row[k] for k in ('scope', 'index', 'file', 'line', 'classification', 'evidence')}))
raise SystemExit(1 if report['total_counts']['unresolved'] else 0)
