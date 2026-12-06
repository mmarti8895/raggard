from pathlib import Path
import bz2, collections, contextlib, hashlib, io, json, os, subprocess, sys
from unittest.mock import patch
root=Path('/tmp/raggard-resume-05/native-advisories')
repo=Path('/home/mars/Desktop/projects/raggard')

def sha(b):return hashlib.sha256(b).hexdigest()
def guard(event,args):
    if event=='open':
        path,mode,flags=args
        if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):raise RuntimeError('review disallows writes')
    if event.startswith('socket.'):raise RuntimeError('review disallows network')
    if event=='subprocess.Popen' and args[0] not in ('/usr/bin/dpkg','/usr/bin/dpkg-query'):raise RuntimeError('review disallows this subprocess')
sys.addaudithook(guard)
manifest=(root/'MANIFEST.sha256').read_text()
assert sha(manifest.encode())=='ef32547f1a81612efbfd1f9f63e7bddd235656414923099dbc5e7c58a0fdb0ed'
rows=[s.split('  ',1) for s in manifest.splitlines()]
assert len(rows)==65 and all(not (root/name).is_symlink() and sha((root/name).read_bytes())==h for h,name in rows)
assert not any(name=='raw/noble.cve.oval.xml' or '__pycache__' in name for _,name in rows)
print(json.dumps({'check':'manifest','entries':len(rows),'bytes':sum((root/name).stat().st_size for _,name in rows),'pass':True}))
compressed=root/'raw/noble.cve.oval.xml.bz2'
assert sha(compressed.read_bytes())=='05989918204ee19d8d2805c56078003f668ea172386b1716e901238089da908d'
h=hashlib.sha256();n=0
with bz2.open(compressed,'rb') as stream:
    while chunk:=stream.read(1048576):
        n+=len(chunk);assert n<=536870912;h.update(chunk)
assert n==308359039 and h.hexdigest()=='614dd4f13014649af93e31204468cce2c1abac964d0a0611f434fce1287dd899'
print(json.dumps({'check':'streamed_compressed_feed','expanded_bytes':n,'expanded_sha256':h.hexdigest(),'pass':True}))
scope=json.loads((root/'inventory-scope.json').read_text())
sets=[]
for record in scope['input_inventories']:
    raw=(repo/record['path']).read_bytes();assert sha(raw)==record['sha256']
    inv=json.loads(raw);sets.append({o['fields'] for lib in inv['host_libraries'] for o in lib['ownership']})
assert sets[0]==sets[1] and len(sets[0])==30
host=[p for p in scope['packages'] if p['scope']=='host_candidate']
assert {'\t'.join(p[k] for k in ('binary','binary_version','source','source_version')) for p in host}==sets[0]
argv=['/usr/bin/dpkg-query','--show','--showformat=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n',*sorted(p['binary'] for p in host)]
r=subprocess.run(argv,capture_output=True,text=True,timeout=20,env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'})
assert r.returncode==0 and not r.stderr and set(r.stdout.splitlines())==sets[0]
anchors=json.loads((root/'identity-anchors.json').read_text())
archives=[p for p in scope['packages'] if p['scope']=='retained_native_archive']
assert len(archives)==3
for p in archives:
    a=next(a for a in inv['artifacts'] if a['sha256']==p['sha256'])
    c=next(c for c in anchors['retained_deb_control_fields'] if c['sha256']==p['sha256'])
    assert a['control_fields']==c['control_fields']
    fields=dict(line.split(': ',1) for line in c['control_fields'].splitlines())
    assert fields['Package']+':'+fields['Architecture']==p['binary'] and fields['Version']==p['binary_version']
    assert fields.get('Source',fields['Package'])==p['source']
print(json.dumps({'check':'inventory_and_current_metadata','host_identities':len(host),'retained_archives':len(archives),'current_dpkg_exit':r.returncode,'pass':True}))
retrievals=[json.loads(s) for s in (root/'retrievals.jsonl').read_text().splitlines()]
good=[r for r in retrievals if r.get('status')==200]
assert len(good)==16
for r in good:assert r['method']=='GET' and sha((root/r['path']).read_bytes())==r['sha256'] and (root/r['path']).stat().st_size==r['bytes']
assert len([r for r in retrievals if r['method']=='POST'])==1 and 'error' in retrievals[0] and not (root/'raw/osv-response.json').exists()
print(json.dumps({'check':'retained_retrieval_hashes','static_gets':len(good),'failed_post_records':1,'pass':True}))
cache={};original_read=Path.read_text
allowed={'selected-predicates.json','package-advisories.json','version-comparisons.json','version-controls.json','advisory-summary.json','package-summary.tsv'}
def capture(self,data,*args,**kwargs):
    assert self.parent==root and self.name in allowed
    cache[self]=data
    return len(data)
def read(self,*args,**kwargs):return cache[self] if self in cache else original_read(self,*args,**kwargs)
for name in ['version_controls.py','extract_predicates.py','compare_predicates.py','summarize.py']:
    code=(root/name).read_text();out=io.StringIO();exitcode=0
    with patch.object(Path,'write_text',capture),patch.object(Path,'read_text',read),contextlib.redirect_stdout(out):
        try:exec(compile(code,str(root/name),'exec'),{'__name__':'__main__','__file__':str(root/name)})
        except SystemExit as e:exitcode=e.code
    assert exitcode==0
    print(json.dumps({'check':'read_only_source_execution','script':name,'source_sha256':sha(code.encode()),'exit_code':exitcode,'stdout_sha256':sha(out.getvalue().encode())}))
for name in sorted(allowed):
    produced=cache[root/name].encode();expected=(root/name).read_bytes();assert produced==expected
    print(json.dumps({'check':'in_memory_output_reproduction','file':name,'sha256':sha(produced),'byte_identical':True}))
controls=json.loads(cache[root/'version-controls.json']);assert len(controls['controls'])==8 and all(c['pass'] for c in controls['controls'])
comparisons=json.loads(cache[root/'version-comparisons.json']);assert len(comparisons['commands'])==60
packages=json.loads(cache[root/'package-advisories.json'])['packages']
counter=collections.Counter(f['disposition'] for p in packages for f in p['findings'])
assert counter=={'below_fixed_version':59,'fixed_boundary_satisfied':393,'unresolved_no_fixed_version_predicate':211}
below={f['cve'] for p in packages for f in p['findings'] if f['disposition']=='below_fixed_version'}
unknown={f['cve'] for p in packages for f in p['findings'] if f['disposition']=='unresolved_no_fixed_version_predicate'}
assert len(below)==30 and len(unknown)==82
assert all(not p['findings'] and p['disposition']=='unsupported_distribution_build' for p in packages if p['source']=='systemd')
print(json.dumps({'check':'controls_and_counts','version_controls':8,'distinct_dpkg_comparisons':60,'expanded_counts':dict(counter),'distinct_below_cves':len(below),'distinct_unknown_cves':len(unknown),'pass':True}))
assert all(sha((root/name).read_bytes())==h for h,name in rows)
print(json.dumps({'check':'frozen_inputs_unchanged','manifest_entries':len(rows),'pass':True,'limitations':['No author replay.py CLI invocation; four author sources executed with in-memory writes and readonly audit guard.','No whole OVAL definition or runtime vulnerability acceptance.','No files modified and no network requests.']}))
