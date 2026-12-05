import ast,hashlib,importlib.util,json,sys
from pathlib import Path
out=Path('/tmp/raggard-resume-05/deps-review/corrected')
source=Path('/tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/qualify.py')
expected='7663601fa90a4b895d00704f7e9b09f34c085a1d5c3db1995ba483b84f47999a'
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
spec=importlib.util.spec_from_file_location('final_review_pg',source);pg=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pg;spec.loader.exec_module(pg)
manifest=source.parents[3]/'docs/phase0/execution/resume-02/native-artifacts.json'
positive=pg.verify_inputs(Path('/tmp/raggard-resume-02/native-root'),manifest)
assert positive['native_member_count']==1579
negative=False
try:pg.verify_inputs(Path('/tmp/raggard-resume-05/pg-lab/review-corrected-file-kinds-01/native-root'),manifest)
except ValueError as e:
 assert str(e)=='Unbound files in the native loader/executable root';negative=True
assert negative
before=ast.parse((out/'frozen-source/qualify.py').read_text());after=ast.parse(source.read_text())
def blocks(tree):return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
a,b=blocks(before),blocks(after)
changed=[name for name in a.keys()|b.keys() if a.get(name)!=b.get(name)]
assert changed==['verify_inputs']
result={'source_sha256':expected,'positive_native_member_count':positive['native_member_count'],'python_packages':positive['python_packages'],'independent_original_fifo_reproducer_now_rejected':negative,'candidate_code_executed':False,'server_started':False,'changed_function_or_class_ASTs_from_live_verified_source':changed,'live_verified_source_sha256':hashlib.sha256((out/'frozen-source/qualify.py').read_bytes()).hexdigest(),'interruption_test_sha256':hashlib.sha256(source.with_name('test_interruption.py').read_bytes()).hexdigest(),'scope':'Final edit only adds stat import and preflight file-kind guards; no repeated live suite claimed.'}
(out/'final-boundary-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
