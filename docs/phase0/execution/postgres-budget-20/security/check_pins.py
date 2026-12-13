import ast,hashlib,json
from pathlib import Path
repo=Path('/home/mars/Desktop/projects/raggard');root=repo/'evaluation/dependencies/postgres_controls';base=repo/'docs/phase0/execution/postgres-budget-20';out=Path('/tmp/raggard-pg-budget-20/security')
baseline=json.loads((base/'baseline.json').read_text());own=json.loads((out/'baseline.json').read_text());receipt=json.loads((base/'pin-receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def const(path,key):
 for n in ast.parse(path.read_bytes()).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in n.targets):return ast.literal_eval(n.value)
 raise AssertionError(key)
for p,digest in baseline.items():
 assert own[p]==digest==sha(base/'baseline-source'/p)==sha(out/'baseline'/p)
assert sha(root/'qualify.py')==receipt['qualifier_sha256']=='df83b4e65d620872f1b4ec19221888642bbf980642cd3ab21667e0128e842082'
assert sha(root/'test_qualify_budgets.py')==receipt['new_test_sha256']=='7944fa4cd047596a1ca698e34b0cd2533a8e9463a3ed32b189a00bbae1ab600d'
manifest=repo/'eval/manifests/postgresql-namespace-candidate.json'
links=[(root/'historical_tests.py','SOURCE_HASHES',root/'qualify.py'),(manifest,'qualifier_sha256',root/'qualify.py'),(root/'namespace.py','MANIFEST_SHA',manifest),(root/'test_namespace_interruption.py','ENTRY_SHA256',root/'namespace.py'),(root/'index_profile.py','NAMESPACE_SHA',root/'namespace.py'),(root/'index.py','PROFILE_SHA',root/'index_profile.py'),(root/'prepare_index.py','PROFILE_SHA',root/'index_profile.py'),(root/'test_index_interruption.py','ENTRY_SHA256',root/'index.py')]
records=[]
for consumer,field,source in links:
 relative=str(consumer.relative_to(repo));prior=(base/'baseline-source'/relative).read_text();old=baseline[str(source.relative_to(repo))];new=sha(source)
 value=json.loads(consumer.read_text())[field] if consumer.suffix=='.json' else const(consumer,field)
 if field=='SOURCE_HASHES':value=value['qualify.py']
 assert value==new and prior.count(old)==1 and consumer.read_text()==prior.replace(old,new),relative
 records.append({'path':relative,'before_sha256':baseline[relative],'sha256':sha(consumer)})
assert records==receipt['pin_updates_in_order']
changed={'evaluation/dependencies/postgres_controls/qualify.py',*[r['path'] for r in records]}
for p,digest in own.items():
 if p not in changed:assert sha(repo/p)==digest,p
oldtree=ast.parse((out/'baseline/evaluation/dependencies/postgres_controls/qualify.py').read_bytes());newtree=ast.parse((root/'qualify.py').read_bytes())
assert len(oldtree.body)==len(newtree.body)
for before,after in zip(oldtree.body,newtree.body):
 if isinstance(before,ast.FunctionDef) and before.name=='qualify':continue
 assert ast.dump(before)==ast.dump(after),getattr(before,'name','top-level')
preserved=[]
for task in ['postgres-credentials-18','postgres-timing-19']:
 directory=repo/'docs/phase0/execution'/task;manifest_data=json.loads((directory/'manifest.json').read_text())
 for f in manifest_data['files']:
  p=directory/f['path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes'],str(p)
 preserved.append({'task':task,'files':len(manifest_data['files']),'status':'unchanged'})
report={'task':'RG-P0-PG-BUDGET-20','status':'PASS','qualifier_sha256':sha(root/'qualify.py'),'new_test_sha256':sha(root/'test_qualify_budgets.py'),'pin_updates':records,'budget20_baseline_matches_independent_snapshot':True,'only_qualify_function_AST_changed':True,'other_original_files_unchanged':True,'frozen_prior_evidence':preserved}
(out/'pin-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
