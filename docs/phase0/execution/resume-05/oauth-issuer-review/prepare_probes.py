import ast
import hashlib
import json
from pathlib import Path
import shutil

r = Path(__file__).resolve().parent
base = Path('/home/mars/Desktop/projects/raggard/evaluation/oauth')
candidate = Path('/tmp/raggard-resume-05/oauth/evaluation/oauth')
paths = ['oauth_eval.py', 'tests/test_oauth_eval.py', 'memory_guard.py', 'test_memory_guard.py', 'README.md']
hashes = {}
for name, origin in [('base', base), ('candidate', candidate)]:
    for rel in paths:
        dest = r/name/rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin/rel, dest)
        hashes[f'{name}/{rel}'] = hashlib.sha256(dest.read_bytes()).hexdigest()
source = (r/'candidate/oauth_eval.py').read_text()
old = (r/'base/oauth_eval.py').read_text()
assert hashes['candidate/oauth_eval.py'] == '191a40e1ae58a4e7596cfdc54e40ec048bf4b4ab45d77f22b6472d78945dbada'
mutations = {
 'skip-issuer': ('if "iss" in params and params["iss"] != _ISSUER:', 'if False:'),
 'normalize-slash': ('params["iss"] != _ISSUER', 'params["iss"].rstrip("/") != _ISSUER'),
 'require-issuer': ('if "iss" in params and params["iss"] != _ISSUER:', 'if params.get("iss") != _ISSUER:'),
 'skip-duplicate': ('if len(params) != len(pairs):', 'if False:'),
 'skip-unknown': ('if not set(params) <= {"code", "state", "client_id", "scope", "error", "error_description", "error_uri", "iss"}:', 'if False:'),
 'skip-state-with-issuer': ('if not secrets.compare_digest(params.get("state", ""), self.state):', 'if "iss" not in params and not secrets.compare_digest(params.get("state", ""), self.state):'),
}
for name, (before, after) in mutations.items():
    assert source.count(before) == 1, name
    target = r/('mutant-'+name)
    shutil.copytree(r/'candidate', target, dirs_exist_ok=True)
    changed = source.replace(before, after)
    compile(changed, str(target/'oauth_eval.py'), 'exec')
    (target/'oauth_eval.py').write_text(changed)
shutil.copytree(r/'candidate', r/'feature-red', dirs_exist_ok=True)
shutil.copyfile(r/'base/oauth_eval.py', r/'feature-red/oauth_eval.py')

def symbols(source):
    tree = ast.parse(source)
    result = {}
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            if n.name == '_Attempt':
                for method in n.body:
                    if isinstance(method, ast.FunctionDef):
                        result[n.name+'.'+method.name] = ast.dump(method, include_attributes=False)
            else:
                result[n.name] = ast.dump(n, include_attributes=False)
        elif isinstance(n, ast.Assign):
            result[ast.unparse(n.targets[0])] = ast.dump(n, include_attributes=False)
    return result
b, c = symbols(old), symbols(source)
changed_symbols = [k for k in b if c.get(k) != b[k]]
assert set(changed_symbols) == {'_SOURCE_DOC_HASHES', '_CallbackCategory', '_Attempt.parse'}
def tests(path):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(path.read_text())) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
bt,ct=tests(r/'base/tests/test_oauth_eval.py'),tests(r/'candidate/tests/test_oauth_eval.py')
test_changed=[k for k in bt if ct.get(k)!=bt[k]]
assert test_changed == ['test_synthetic_cli_reports_callback_diagnostics_after_real_loopback']
contract=Path('/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/oauth-issuer-contract.md')
contract_hash=hashlib.sha256(contract.read_bytes()).hexdigest()
assert contract_hash == 'ac2fd72eee4b890093a1c1a315103ca558baf06c1ee864503cbe02282ceab5b0'
static={'changed_source_symbols':changed_symbols,'unchanged_source_symbols':sorted(k for k in b if k not in changed_symbols),'baseline_tests':len(bt),'candidate_tests':len(ct),'modified_tests':test_changed,'removed_tests':sorted(set(bt)-set(ct)),'new_tests':sorted(set(ct)-set(bt)),'contract_sha256':contract_hash,'contract_reference_matches':contract_hash in source,'no_assertion_test_methods':[k for k,v in ct.items() if 'assert' not in v],'suppressed':[]}
(r/'static-scope.json').write_text(json.dumps(static,indent=2)+'\n')
(r/'hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
print(json.dumps(static,sort_keys=True))
