"""Bounded offline triage. Never emits candidate values, token contents or signing keys."""

import ast
import base64
import hashlib
import hmac
import json
from pathlib import Path
import re
import zipfile


root = Path('/home/mars/Desktop/projects/raggard')
output = Path('/tmp/raggard-resume-02/secret-triage')
findings = json.loads(Path('/tmp/raggard-resume-02/gitleaks-worktree.json').read_text())
if len(findings) != 8:
    raise RuntimeError('Unexpected finding count')
results = []
for index, finding in enumerate(findings):
    path = root / finding['File']
    data = json.loads(path.read_text())
    item = {'index': index, 'rule': finding['RuleID'], 'file': finding['File'],
            'line': finding['StartLine'], 'fingerprint': finding['Fingerprint']}
    if finding['RuleID'] == 'generic-api-key':
        line = path.read_text().splitlines()[finding['StartLine'] - 1]
        match = re.match(r'\s*"([^"]+)"\s*:\s*"([0-9a-f]{64})"', line)
        if match is None:
            item.update(classification='unresolved', evidence={'reason': 'Not a SHA-256 manifest entry'})
        else:
            member, expected = match.groups()
            if finding['File'] == 'docs/phase0/artifact-manifest.json':
                subject = root / member
                verified = hashlib.sha256(subject.read_bytes()).hexdigest() == expected
                evidence = {'kind': 'document SHA-256 manifest', 'subject': member,
                            'digest_matches_actual_file': verified}
            elif finding['File'] == 'docs/phase0/dependency-results/dependencies/specialist-summary.json':
                subject = root / 'docs/phase0/dependency-results/dependencies' / member
                verified = hashlib.sha256(subject.read_bytes()).hexdigest() == expected
                evidence = {'kind': 'retained advisory artifact SHA-256', 'subject': str(subject.relative_to(root)),
                            'digest_matches_actual_file': verified}
            else:
                wheel = Path('/tmp/raggard-execution/dependencies/artifacts/dspy-3.5.0-py3-none-any.whl')
                with zipfile.ZipFile(wheel) as archive:
                    member_verified = hashlib.sha256(archive.read(member)).hexdigest() == expected
                wheel_verified = hashlib.sha256(wheel.read_bytes()).hexdigest() == data['dspy']['wheel_sha256']
                installed = Path('/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages') / member
                installed_verified = hashlib.sha256(installed.read_bytes()).hexdigest() == expected
                verified = member_verified and wheel_verified and installed_verified
                evidence = {'kind': 'DSPy source-member SHA-256', 'wheel': wheel.name, 'member': member,
                            'wheel_identity_matches_manifest': wheel_verified,
                            'digest_matches_wheel_member': member_verified,
                            'digest_matches_installed_source': installed_verified}
            item.update(classification='false_positive' if verified else 'unresolved', evidence=evidence)
    elif finding['RuleID'] == 'jwt':
        description = data['info']['description']
        tokens = re.findall(r'eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', description)
        if len(tokens) != 1:
            raise RuntimeError('Unexpected number of public documentation tokens')
        token = tokens[0]
        example = None
        for line in description.splitlines():
            if 'jwt.encode(' not in line:
                continue
            tree = ast.parse(line.strip().removeprefix('>>> ').strip())
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'encode':
                    payload = ast.literal_eval(node.args[0])
                    key = ast.literal_eval(node.args[1])
                    algorithm = next(ast.literal_eval(k.value) for k in node.keywords if k.arg == 'algorithm')
                    example = (payload, key, algorithm)
        if example is None:
            raise RuntimeError('Public token encoding example not found')
        payload, key, algorithm = example
        parts = token.split('.')
        decode = lambda value: base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))
        header = json.loads(decode(parts[0]))
        decoded_payload = json.loads(decode(parts[1]))
        key_bytes = key.encode() if isinstance(key, str) else key
        signature = hmac.new(key_bytes, '.'.join(parts[:2]).encode(), hashlib.sha256).digest()
        signature_verified = hmac.compare_digest(signature, decode(parts[2]))
        payload_verified = decoded_payload == payload
        algorithm_verified = algorithm == 'HS256' and header.get('alg') == algorithm
        wheels = list(Path('/tmp/raggard-resume-02/artifacts/wheels').glob('pyjwt-2.15.1-*.whl'))
        if len(wheels) != 1:
            raise RuntimeError('Expected exact PyJWT wheel missing')
        with zipfile.ZipFile(wheels[0]) as archive:
            metadata_name = next(name for name in archive.namelist() if name.endswith('.dist-info/METADATA'))
            wheel_metadata = archive.read(metadata_name).decode()
        documentation_verified = token in wheel_metadata and 'jwt.encode(' in wheel_metadata
        verified = signature_verified and payload_verified and algorithm_verified and documentation_verified
        item.update(classification='false_positive' if verified else 'unresolved', evidence={
            'kind': 'public PyJWT documentation example', 'package': data['info']['name'],
            'version': data['info']['version'], 'homepage': data['info']['project_urls']['Homepage'],
            'description_token_count': len(tokens), 'signed_with_key_literal_from_public_example': signature_verified,
            'decoded_payload_matches_public_encode_example': payload_verified,
            'algorithm_matches_example': algorithm_verified,
            'same_token_present_in_exact_published_wheel_metadata': documentation_verified,
            'wheel': wheels[0].name, 'verification': 'Offline standard-library HMAC-SHA256; no token use or network request'})
    else:
        item.update(classification='unresolved', evidence={'reason': 'Unexpected rule'})
    results.append(item)

report = {'task': 'RG-P0-SECRET-TRIAGE-02', 'scope': 'Only the eight retained redacted scanner findings',
          'requirements': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024'],
          'counts': {status: sum(row['classification'] == status for row in results)
                     for status in ['real_secret', 'unresolved', 'false_positive']},
          'results': results, 'limitations': 'This is finding triage, not a new scan or a claim that the repository contains no secrets.',
          'changes': 'Temporary triage reports only. No scanner rules, configuration or repository files changed.'}
(output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps(report['counts']))
