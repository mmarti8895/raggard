import ast, copy, hashlib, json, re, tomllib, zipfile
from pathlib import Path
from email.parser import BytesParser
import jsonschema
from referencing import Registry
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.markers import default_environment
root=Path('/home/mars/Desktop/projects/raggard')
base=root/'docs/phase0/execution/resume-05'
out=Path('/tmp/raggard-resume-05/deps-review')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
bom=read(base/'sbom/python-evaluation.cdx.json'); schema=read(base/'sbom/bom-1.5.schema.json'); validation=read(base/'sbom/validation.json')
assert digest(base/'sbom/python-evaluation.cdx.json')==validation['bom_sha256']
assert digest(base/'sbom/bom-1.5.schema.json')==validation['schema_sha256']
def deny(uri): raise RuntimeError('Network schema retrieval denied: '+uri)
validator=jsonschema.Draft7Validator(schema, registry=Registry(retrieve=deny))
assert not list(validator.iter_errors(bom))
bad=copy.deepcopy(bom);bad['components'][0]['type']='invalid'
assert list(validator.iter_errors(bad))
inv=read(root/'docs/phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json')
identity=lambda n,v:(canonicalize_name(n),v)
expected={identity(p['name'],p['version']) for p in inv['packages']}
actual={identity(p['name'],p['version']) for p in bom['components']}
assert len(expected)==len(actual)==len(bom['components'])==71 and actual==expected
bad=copy.deepcopy(bom);bad['components'].pop();assert {identity(p['name'],p['version']) for p in bad['components']}!=expected
bindings=read(base/'sbom/artifact-bindings.json')
assert {identity(p['name'],p['version']) for p in bindings}==expected
for b in bindings:
 assert digest(Path('/tmp/raggard-resume-02/artifacts/wheels')/b['wheel'])==b['sha256']
 p=next(p for p in inv['packages'] if identity(p['name'],p['version'])==identity(b['name'],b['version']))
 assert b['sha256']==p['artifacts'][0]['downloaded_sha256']
refs={p['bom-ref']:p['name'] for p in bom['components']};refs[bom['metadata']['component']['bom-ref']]=bom['metadata']['component']['name']
assert len(refs)==72
for d in bom['dependencies']:
 assert d['ref'] in refs and all(x in refs for x in d['dependsOn'])
lock=tomllib.loads((base/'sbom/uv.lock').read_text())
bomdeps={refs[d['ref']]:{canonicalize_name(refs[x]) for x in d['dependsOn']} for d in bom['dependencies']}
lockdeps={p['name']:{d['name'] for d in p.get('dependencies',[])} for p in lock['package']}
requested_extras={}
for p in lock['package']:
 for d in p.get('dependencies',[]): requested_extras.setdefault(d['name'],set()).update(d.get('extra',[]))
for p in lock['package']:
 for extra in requested_extras.get(p['name'],set()):
  lockdeps[p['name']].update(d['name'] for d in p.get('optional-dependencies',{}).get(extra,[]))
lockdeps.pop(bom['metadata']['component']['name'])
assert bomdeps==lockdeps
# Compare retained wheel requirements for default extras; note optional extras separately.
environment=default_environment();environment.update(python_version='3.12',python_full_version='3.12.3',sys_platform='linux',platform_machine='x86_64',extra='')
wheel_diffs=[]
for b in bindings:
 with zipfile.ZipFile(Path('/tmp/raggard-resume-02/artifacts/wheels')/b['wheel']) as z:
  md=BytesParser().parsebytes(z.read(next(n for n in z.namelist() if n.endswith('.dist-info/METADATA'))))
  deps={canonicalize_name(r.name) for text in md.get_all('Requires-Dist',[]) for r in [Requirement(text)] if not r.marker or any(r.marker.evaluate(dict(environment,extra=extra)) for extra in {''}|requested_extras.get(canonicalize_name(b['name']),set()))}
 actualdeps=bomdeps[canonicalize_name(b['name'])]
 if deps!=actualdeps: wheel_diffs.append({'package':b['name'],'default_wheel_only':sorted(deps-actualdeps),'bom_only':sorted(actualdeps-deps)})
request=read(base/'advisories/osv-request.json');response=read(base/'advisories/osv-response.json');lookup=read(base/'advisories/lookup.json');amap=read(base/'advisories/artifact-map.json')
assert digest(base/'advisories/osv-request.json')==lookup['request_sha256']
assert digest(base/'advisories/osv-response.json')==lookup['response_sha256']
assert len(request['queries'])==len(response['results'])==71
assert {identity(q['package']['name'],q['version']) for q in request['queries']}==expected
mapped={identity(r['name'],r['version']):r for r in amap['rows']}
for q,r in zip(request['queries'],response['results']):
 key=identity(q['package']['name'],q['version']);row=mapped[key]
 assert sorted(row['advisory_ids'])==sorted(v['id'] for v in r.get('vulns',[]))
 assert row['wheel_sha256']==[next(b['sha256'] for b in bindings if identity(b['name'],b['version'])==key)]
for alias in read(base/'advisories/alias-evidence.json'):
 original=read(root/alias['path']);assert original['id']==alias['id'] and sorted(original['aliases'])==sorted(alias['aliases'])
record={'schema':'pass','components':71,'identity_equality':'pass','wheel_hashes':71,'dependency_rows':len(bomdeps),'edges':sum(map(len,bomdeps.values())),'bom_matches_lock_graph':True,'default_wheel_graph_differences':wheel_diffs,'advisory_identity_hash_alias_mapping':'pass','negative_controls':['invalid type rejected','omitted identity rejected'],'schema_network_retrieval':'denied','limitations':'Optional extras require graph-context interpretation. No native/vendor/runtime/model/image closure or vulnerability absence claim.'}
(out/'artifact-audit.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
