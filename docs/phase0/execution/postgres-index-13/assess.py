"""Read-only metadata/source assessment. No selected dependency imports/execution."""
import gzip, hashlib, json, os, pathlib, zipfile
R=pathlib.Path('/home/mars/Desktop/projects/raggard')
O=pathlib.Path('/tmp/raggard-pg-index-13')
P='docs/phase0/execution/postgres-local-01/'
def sha(b): return hashlib.sha256(b).hexdigest()
def rec(path):
 p=pathlib.Path(path); b=p.read_bytes(); return {'path':str(p),'size':len(b),'sha256':sha(b)}
def paragraphs(text):
 for block in text.split('\n\n'):
  result={}; key=None
  for line in block.splitlines():
   if line.startswith(' ') and key: result[key]+='\n'+line
   elif ': ' in line: key,value=line.split(': ',1); result[key]=value
  if result: yield result
manifest=json.loads((R/P/'MANIFEST.json').read_text())['entries']
inputs=[P+'metadata/'+n for n in ('main-Packages.gz','InRelease','authentication.json','ACCC4CF8.asc','pgdg.gpg','selected-packages.json')]+[P+n for n in ('packaging-limits.json','loader-observations.json','independent-review.json')]
checks=[]
for rel in inputs:
 x=rec(R/rel); x['historical_manifest_sha256']=manifest[rel]; x['matches']=x['sha256']==manifest[rel]; checks.append(x)
assert all(x['matches'] for x in checks)
rows=list(paragraphs(gzip.decompress((R/P/'metadata/main-Packages.gz').read_bytes()).decode()))
choices=[x for x in rows if x.get('Package')=='postgresql-16-pgvector' and x.get('Version','').startswith('0.8.7') and x.get('Architecture')=='amd64']
selected=[x for x in choices if x['Version']=='0.8.7-2.pgdg24.04+1']; assert len(selected)==1
candidate=selected[0]
assert candidate['SHA256']=='8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2'
inrelease=(R/P/'metadata/InRelease').read_text()
release_lines=[l for l in inrelease.splitlines() if 'main/binary-amd64/Packages.gz' in l or l.startswith(('Date:','Valid-Until:'))]
assert any(checks[0]['sha256'] in l for l in release_lines)
status=list(paragraphs(pathlib.Path('/var/lib/dpkg/status').read_text()))
host_status=[{k:x[k] for k in ('Package','Status','Architecture','Version') if k in x} for x in status if x.get('Package') in ('libc6','libllvm19','postgresql-16','postgresql-16-jit-llvm')]
wp=pathlib.Path('/tmp/raggard-pg-namespace-04/wheels')
wheels=list(wp.glob('langgraph_checkpoint_postgres-*.whl')); assert len(wheels)==1, wheels
wheel=wheels[0]; sources=[]
closure_path=R/'docs/phase0/execution/postgres-namespace-11/closure.json'
closure=json.loads(closure_path.read_text())
wheel_choice=next(x for x in closure if x['name']=='langgraph-checkpoint-postgres')
assert wheel.name==wheel_choice['filename'] and sha(wheel.read_bytes())==wheel_choice['sha256'] and wheel.stat().st_size==wheel_choice['size']
with zipfile.ZipFile(wheel) as z:
 for name in ('langgraph/store/postgres/base.py','langgraph/store/postgres/aio.py'):
  b=z.read(name); installed=pathlib.Path('/tmp/raggard-pg-namespace-04/venv/lib/python3.12/site-packages')/name
  sources.append({'wheel_member':name,'wheel_member_sha256':sha(b),'installed':rec(installed),'matches':installed.read_bytes()==b})
assert all(x['matches'] for x in sources)
# Bounded file-name inventory only. No symlink traversal. Permission errors retained.
roots=[pathlib.Path('/tmp'),R/'.local',pathlib.Path('/var/cache/apt/archives')]
found=[]; errors=[]; entries=0
for root in roots:
 for base,dirs,files in os.walk(root,followlinks=False,onerror=lambda e: errors.append(str(e))):
  dirs[:]=[d for d in dirs if not pathlib.Path(base,d).is_symlink()]
  for name in files:
   entries+=1
   low=name.lower()
   if ('pgvector' in low and low.endswith(('.deb','.tar.gz','.tar.xz','.zip','.dsc'))) or name in ('vector.so','vector.control'):
    p=pathlib.Path(base,name); found.append({'path':str(p),'symlink':p.is_symlink(),**({} if p.is_symlink() else rec(p))})
report={'scope':'Read-only data inspection; no download, selected code import, native execution, repository write, or acceptance claim',
 'chain_hash_checks':checks,'inrelease_index_lines':release_lines,
 'historical_signature_receipt':json.loads((R/P/'metadata/authentication.json').read_text()),
 'signature_validation_fresh':False,'candidate':candidate,
 'archive_url':'https://apt.postgresql.org/pub/repos/apt/'+candidate['Filename'],
 'other_retained_087_packaging_revisions':[{'version':x['Version'],'sha256':x['SHA256']} for x in choices if x is not candidate],
 'original_native_selection':json.loads((R/P/'metadata/selected-packages.json').read_text()),
 'host_dpkg_metadata':host_status,'adapter_selection':wheel_choice,'adapter_closure_receipt':rec(closure_path),'adapter_wheel':rec(wheel),'source_byte_correspondence':sources,
 'artifact_inventory':{'roots':[str(p) for p in roots],'files_considered':entries,'matches':found,'errors':errors,'limit':'No symlink traversal; permission errors mean inventory is not exhaustive'},
 'assessor':rec(__file__)}
(O/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'chain_checks':len(checks),'all_match':True,'candidate':candidate['Version'],'source_matches':len(sources),'inventory_matches':found,'inventory_errors':len(errors),'host_dpkg_metadata':host_status},indent=2))
