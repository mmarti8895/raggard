from pathlib import Path
import datetime,hashlib,json,subprocess
ROOT=Path('/tmp/raggard-resume-05/native-advisories')
REPO=Path('/home/mars/Desktop/projects/raggard')
paths=['docs/phase0/execution/resume-05/native/run-03/inventory.json','docs/phase0/execution/resume-05/dependency-review/native-replay-01/inventory.json']
inputs=[];sets=[]
for path in paths:
 raw=(REPO/path).read_bytes();d=json.loads(raw)
 inputs.append({'path':path,'sha256':hashlib.sha256(raw).hexdigest()})
 sets.append(sorted({o['fields'] for h in d['host_libraries'] for o in h['ownership']}))
if sets[0]!=sets[1]:raise RuntimeError('review inventory differs')
rows=[]
for text in sets[1]:
 binary,version,source,source_version=text.split('\t')
 rows.append({'scope':'host_candidate','binary':binary,'binary_version':version,'source':source,'source_version':source_version,'mapping':'unsupported_pop_derivative' if 'pop' in source_version else 'ubuntu_source_version_identity','library_evidence':[{'path':h['path'],'sha256':h['sha256']} for h in d['host_libraries'] if any(o['package']==binary for o in h['ownership'])]})
for a in d['artifacts']:
 if a['identity'].startswith('deb:'):
  name,version=a['identity'][4:].split('@')
  rows.append({'scope':'retained_native_archive','binary':name+':amd64','binary_version':version,'source':'postgresql-16','source_version':version,'sha256':a['sha256'],'mapping':'ubuntu_source_version_identity'})
observed={'task':'RG-P0-DEPS-NATIVE-ADVISORIES-05','observed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requirements':['CORE-009','CORE-011','CORE-012','HUB-024'],'input_inventories':inputs,'review_inventory_identity_agreement':True,'packages':rows}
(ROOT/'inventory-scope.json').write_text(json.dumps(observed,indent=2)+'\n')
packages=sorted({r['binary'] for r in rows if r['scope']=='host_candidate'})
commands=[['/usr/bin/dpkg-query','--show','--showformat=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n',*packages],['/usr/bin/apt-cache','policy',*packages],['/usr/bin/dpkg','--version']]
results=[]
for i,cmd in enumerate(commands):
 r=subprocess.run(cmd,capture_output=True,timeout=20,env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'})
 if len(r.stdout)+len(r.stderr)>1024*1024:raise RuntimeError('bounded command output exceeded')
 record={'argv':cmd,'exit_code':r.returncode,'timeout_seconds':20,'output_bound':1024*1024,'environment':{'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'}}
 for key in ['stdout','stderr']:
  p=ROOT/'logs'/f'local-{i}.{key}';p.write_bytes(getattr(r,key));record[key]={'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 results.append(record)
 if i==0 and r.returncode==0: observed['live_dpkg_matches_reviewed_inventory']=sorted(r.stdout.decode().splitlines())==sets[1]
(ROOT/'local-commands.json').write_text(json.dumps(results,indent=2)+'\n')
(ROOT/'os-release.txt').write_bytes(Path('/etc/os-release').read_bytes())
(ROOT/'inventory-scope.json').write_text(json.dumps(observed,indent=2)+'\n')
sources=sorted({(r['source'],r['source_version']) for r in rows if r['mapping']=='ubuntu_source_version_identity'})
request={'queries':[{'package':{'ecosystem':'Ubuntu:24.04:LTS','name':name},'version':version} for name,version in sources]}
(ROOT/'osv-request.json').write_text(json.dumps(request,indent=2)+'\n')
print('rows',len(rows),'mapped_sources',len(sources),'live_metadata_agrees',observed.get('live_dpkg_matches_reviewed_inventory'))
