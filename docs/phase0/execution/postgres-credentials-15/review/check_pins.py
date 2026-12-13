import ast, hashlib, json
from pathlib import Path

repo=Path('/home/mars/Desktop/projects/raggard')
controls=repo/'evaluation/dependencies/postgres_controls'
receipt_path=repo/'docs/phase0/execution/postgres-credentials-15/source-receipt.json'
receipt=json.loads(receipt_path.read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def constants(path):
    values={}
    for node in ast.parse(path.read_text()).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and isinstance(node.value,ast.Constant):
            values[node.targets[0].id]=node.value.value
    return values
for path,expected in receipt['sources'].items():assert sha(repo/path)==expected,path
pins=[]
for source,key,target in [
 ('test_namespace_interruption.py','ENTRY_SHA256',controls/'namespace.py'),
 ('index_profile.py','NAMESPACE_SHA',controls/'namespace.py'),
 ('prepare_index.py','PROFILE_SHA',controls/'index_profile.py'),
 ('index.py','PROFILE_SHA',controls/'index_profile.py'),
 ('test_index_interruption.py','ENTRY_SHA256',controls/'index.py'),
 ('index.py','FIXTURE_SHA',repo/'evaluation/dependencies/test_postgres_index.py'),
 ('index_profile.py','MANIFEST_SHA',repo/'eval/manifests/postgresql-index-candidate.json'),
 ('namespace.py','MANIFEST_SHA',repo/'eval/manifests/postgresql-namespace-candidate.json')]:
    value=constants(controls/source)[key]
    assert value==sha(target),(source,key)
    pins.append({'source':source,'constant':key,'target':str(target),'sha256':value})
unchanged={
 'evaluation/dependencies/postgres_controls/qualify.py':'2762092f95a7f2e122a8431fff59b07afe265eecc685de96f1449f06f8415e65',
 'evaluation/dependencies/postgres_controls/test_qualify.py':'410bcc34d551ba9f48aaea331ee226de49ff9e2bbe385302cc51c795da2b44db',
 'evaluation/dependencies/postgres_controls/historical_tests.py':'864465fc9436b8de0e026f7ac0011c654c35e16d8f488e994404f882f7b4932f',
 'evaluation/dependencies/postgres_controls/test_historical_tests.py':'5419dff9f416696338ad11e3b0029fe10fec879d04482c4401cd9c3750e27405',
 'evaluation/dependencies/test_postgres_namespace.py':'742033e43acffc0a3083b752888a9eb85641f8a60f9436a95e6284d22be017c9',
 'evaluation/dependencies/test_postgres_index.py':'a5be1286aac9e98a016a8a74716ed7743271626538cc69596077e6f5be5cfaf4',
 'eval/manifests/postgresql-index-candidate.json':'3bcf437a9d9f19c8a16c1e8aa47a05184e9b7d7620814be3c121f3f7377a3eb7'}
for path,expected in unchanged.items():assert sha(repo/path)==expected,path
old=ast.parse(Path('/tmp/raggard-pg-namespace-12/implementation/namespace.py').read_text())
new=ast.parse((controls/'namespace.py').read_text())
for name in ('activate','verify_namespace','entry_manifest'):
    before=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name==name)
    after=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name==name)
    assert ast.dump(before)==ast.dump(after),name
result={'status':'PASS','source_receipt_sha256':sha(receipt_path),'source_hashes':receipt['sources'],'enforced_pins':pins,'unchanged_original_sources':unchanged,'namespace_activation_and_entry_verification_unchanged':True,'scope':'AST/hash reads only; no imports, credential reads or native execution.'}
Path('/tmp/raggard-pg-credentials-15/review/pin-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'PASS','sources':len(receipt['sources']),'pins':len(pins),'unchanged_originals':len(unchanged)}))
