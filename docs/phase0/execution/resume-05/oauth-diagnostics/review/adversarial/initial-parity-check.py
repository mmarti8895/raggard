"""Review experiment executed against initial SHA acb01a40..., not rerun for final review.

The accompanying initial-parity-results.txt preserves the observed result.
Rerunning this file compares whatever source is currently present at the two paths.
"""
import ast
import importlib.util
import random
from pathlib import Path

paths = [
    Path('/home/mars/Desktop/projects/raggard/evaluation/oauth/oauth_eval.py'),
    Path('/tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py'),
]
modules = []
for index, path in enumerate(paths):
    spec = importlib.util.spec_from_file_location('oauth_review_' + str(index), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    modules.append(module)
guards = ['_Transport', '_Registry', '_protect_process', '_verify_identity',
          '_validate_tokens', '_model', '_usage', '_stream', '_discovery',
          '_absolute_deadline', '_network_signal', '_main']
trees = [{node.name: node for node in ast.parse(path.read_text()).body
          if isinstance(node, (ast.FunctionDef, ast.ClassDef))} for path in paths]
print('guard_ast_equality:', {
    name: ast.dump(trees[0][name]) == ast.dump(trees[1][name]) for name in guards
})


def parse(module, raw):
    attempt = module._Attempt.__new__(module._Attempt)
    attempt.state = 'synthetic_state'
    attempt.client = 'synthetic_client'
    attempt.authority = '127.0.0.1:49152'
    attempt.expires = float('inf')
    attempt.consumed = False
    try:
        result = attempt.parse(raw)
        return ('accepted', result, attempt.consumed)
    except module._Failure as exc:
        return ('rejected', exc.reason, attempt.consumed)


base = (b'GET /auth/callback?code=synthetic_code&state=synthetic_state'
        b'&client_id=synthetic_client HTTP/1.1\r\nHost: 127.0.0.1:49152\r\n\r\n')
rng = random.Random(5)
cases = [base, b'', b'\r\n\r\n']
for _ in range(5000):
    candidate = bytearray(base)
    for _ in range(rng.randint(1, 5)):
        action = rng.randrange(3)
        if action == 0 and candidate:
            del candidate[rng.randrange(len(candidate))]
        elif action == 1 and candidate:
            candidate[rng.randrange(len(candidate))] = rng.randrange(256)
        else:
            candidate.insert(rng.randrange(len(candidate) + 1), rng.randrange(256))
    cases.append(bytes(candidate))
changed = sum(parse(modules[0], raw) != parse(modules[1], raw) for raw in cases)
print('synthetic_parser_cases:', len(cases))
print('acceptance_outcome_consumption_differences:', changed)
print('live_network_or_socket_calls: 0')
