"""Offline independent issuer probes. Outputs labels/counts only, never raw inputs."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
from urllib.parse import quote, urlencode
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path('/tmp/raggard-resume-05/oauth-issuer-review/adversarial')
BASE = Path('/home/mars/Desktop/projects/raggard/evaluation/oauth/oauth_eval.py')
CAND = Path('/tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py')
EXPECTED = {
    'baseline': 'fefdfec553fffdcc7431be29679d410de37a6a30dae2db4e93f20c7bc72c72d1',
    'candidate': '191a40e1ae58a4e7596cfdc54e40ec048bf4b4ab45d77f22b6472d78945dbada',
}

def prohibit_network(event, args):
    if event.startswith('socket.'):
        raise AssertionError('network operation prohibited in offline review')

sys.addaudithook(prohibit_network)

def load(name, path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

baseline = load('baseline', BASE)
candidate = load('candidate', CAND)
checks = 0
categories = {}

def attempt(module, returning=False):
    obj = object.__new__(module._Attempt)
    obj.state = 'synthetic-review-state'
    obj.client = 'synthetic-review-client' if returning else None
    obj.authority = '127.0.0.1:41000'
    obj.expires = time.monotonic() + 60
    obj.consumed = False
    obj.rejections = {c.value: 0 for c in module._CallbackCategory}
    return obj

def request(obj, issuer=None, *, denial=False, extra=(), wrong_state=False):
    pairs = [('state', 'synthetic-wrong-state' if wrong_state else obj.state)]
    pairs += [('error', 'synthetic_denial')] if denial else [
        ('code', 'synthetic-review-code'), ('client_id', 'synthetic-review-client')]
    if issuer is not None:
        pairs.append(('iss', issuer))
    pairs.extend(extra)
    return ('GET /auth/callback?' + urlencode(pairs) + ' HTTP/1.1\r\nHost: '
            + obj.authority + '\r\n\r\n').encode('ascii')

def check(module, obj, raw, category=None, consumed=False):
    global checks
    checks += 1
    try:
        result = obj.parse(raw)
    except module._CallbackRejected as exc:
        actual = exc.category.value
        categories[actual] = categories.get(actual, 0) + 1
        assert actual == category, ('unexpected rejection category', category, actual)
        assert obj.consumed == consumed, ('consumption mismatch', actual)
        assert str(exc) in ('callback_rejected', 'consent_denied')
        return None
    assert category is None, ('unexpected acceptance', category)
    assert obj.consumed is True
    assert result == ('synthetic-review-code', 'synthetic-review-client')
    categories['accepted'] = categories.get('accepted', 0) + 1
    return result

for returning in (False, True):
    for module in (baseline, candidate):
        obj = attempt(module, returning)
        check(module, obj, request(obj))
        obj = attempt(module, returning)
        check(module, obj, request(obj, denial=True), 'consent_denied', True)
    obj = attempt(baseline, returning)
    check(baseline, obj, request(obj, baseline._ISSUER), 'unknown_parameter')
    obj = attempt(candidate, returning)
    raw = request(obj, candidate._ISSUER)
    check(candidate, obj, raw)
    check(candidate, obj, raw, 'attempt_unavailable', True)
    obj = attempt(candidate, returning)
    check(candidate, obj, request(obj, candidate._ISSUER, denial=True), 'consent_denied', True)

# Every one-byte ASCII prefix/suffix and every single-character ASCII substitution.
# Request construction percent-encodes these in memory; none is printed or retained.
issuer = candidate._ISSUER
mutations = {''}
for value in range(128):
    char = chr(value)
    mutations.add(char + issuer)
    mutations.add(issuer + char)
    for index in range(len(issuer)):
        mutations.add(issuer[:index] + char + issuer[index + 1:])
mutations.discard(issuer)
for value in sorted(mutations):
    for denial in (False, True):
        obj = attempt(candidate)
        check(candidate, obj, request(obj, value, denial=denial), 'issuer_mismatch')

for denial in (False, True):
    obj = attempt(candidate)
    check(candidate, obj, request(obj, issuer, denial=denial, extra=(('iss', issuer),)), 'duplicate_parameter')
    obj = attempt(candidate)
    check(candidate, obj, request(obj, issuer, denial=denial, extra=(('synthetic_extra', 'one'),)), 'unknown_parameter')
    obj = attempt(candidate)
    check(candidate, obj, request(obj, issuer, denial=denial, wrong_state=True), 'state_mismatch')
    obj = attempt(candidate)
    obj.expires = time.monotonic() - 1
    check(candidate, obj, request(obj, issuer, denial=denial), 'attempt_unavailable')

# All percent-encoded exact issuer and encoded known key still compare decoded scalars.
obj = attempt(candidate)
raw = request(obj, issuer)
raw = raw.replace(quote(issuer, safe='').encode(), ''.join('%%%02X' % ord(c) for c in issuer).encode())
raw = raw.replace(b'&iss=', b'&%69ss=')
check(candidate, obj, raw)

# Exercise the real wait() method with an in-memory accepted-connection interface.
# An invalid issuer must increment only its fixed counter and permit a later valid callback.
class Connection:
    def __init__(self, raw):
        self.raw = raw
        self.reply_bytes = b''
    def __enter__(self): return self
    def __exit__(self, *unused): pass
    def settimeout(self, value): pass
    def recv(self, size):
        part, self.raw = self.raw[:size], self.raw[size:]
        return part
    def sendall(self, data): self.reply_bytes += data

class Listener:
    def __init__(self, connections): self.connections = iter(connections)
    def settimeout(self, value): pass
    def accept(self): return next(self.connections), ('127.0.0.1', 1)

obj = attempt(candidate)
bad = Connection(request(obj, issuer + '/', denial=True))
good = Connection(request(obj, issuer))
obj.socket = Listener([bad, good])
with patch.object(candidate.select, 'select', return_value=([obj.socket], [], [])):
    assert obj.wait() == ('synthetic-review-code', 'synthetic-review-client')
assert obj.rejections['issuer_mismatch'] == 1
assert sum(obj.rejections.values()) == 1
assert b'400 Bad Request' in bad.reply_bytes and b'200 OK' in good.reply_bytes
for response in (bad.reply_bytes, good.reply_bytes):
    assert b'synthetic' not in response and issuer.encode() not in response
checks += 1

transport = candidate._Transport(time.monotonic() + 60)
diagnostics = {'status': 'available', 'rejections': obj.rejections}
record = candidate._audit_record('0' * 32, transport, 'callback_rejected', 'not_needed', callback_diagnostics=diagnostics)
encoded = json.dumps(record)
assert 'synthetic' not in encoded
assert set(record['callback_diagnostics']['rejections']) == {c.value for c in candidate._CallbackCategory}
assert all(type(v) is int for v in record['callback_diagnostics']['rejections'].values())
checks += 1

def definition_map(path):
    tree = ast.parse(path.read_text())
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            result[node.name] = ast.dump(node)
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    result[node.name + '.' + child.name] = ast.dump(child)
    return result

before, after = definition_map(BASE), definition_map(CAND)
changed = [key for key in set(before) | set(after) if before.get(key) != after.get(key)]
assert changed == ['_Attempt.parse']

def test_methods(path):
    return {node.name: node for node in ast.walk(ast.parse(path.read_text()))
            if isinstance(node, ast.FunctionDef) and node.name.startswith('test')}

before_tests = test_methods(BASE.parent / 'tests/test_oauth_eval.py')
after_tests = test_methods(CAND.parent / 'tests/test_oauth_eval.py')
test_summary = {
    'baseline_count': len(before_tests), 'candidate_count': len(after_tests),
    'removed': sorted(set(before_tests) - set(after_tests)),
    'added': sorted(set(after_tests) - set(before_tests)),
    'modified': sorted(name for name in set(before_tests) & set(after_tests)
                       if ast.dump(before_tests[name]) != ast.dump(after_tests[name])),
}
result = {
    'source_sha256': EXPECTED, 'status': 'pass', 'checks': checks,
    'unique_invalid_issuer_values': len(mutations), 'categories': categories,
    'modified_production_methods': changed, 'test_summary': test_summary,
    'network': 'all socket audit events prohibited; none requested',
    'coverage_limits': ['Existing tests and fixtures inspected only via AST summaries; raw fixture payloads not reviewed.',
                        'Independent probes call parser and real wait method with in-memory connections, not real listener sockets.',
                        'No real browser, callback, credentials, provider endpoints, or full flow invoked.',
                        'Native Codex review is not independent-model coverage.'],
}
(ROOT / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
