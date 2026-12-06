from pathlib import Path
from html.parser import HTMLParser
import gzip, hashlib, io, json, os, re, subprocess, sys, tarfile
root=Path('/tmp/raggard-resume-05/native-disposition-06')
repo=Path('/home/mars/Desktop/projects/raggard')
prior=Path('/tmp/raggard-resume-05/native-advisories')
def sha(data):return hashlib.sha256(data).hexdigest()
def filehash(path):
    h=hashlib.sha256();size=0
    with path.open('rb') as f:
        while block:=f.read(1048576):size+=len(block);h.update(block)
    return size,h.hexdigest()
def guard(event,args):
    if event=='open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):raise RuntimeError('read-only review')
    if event.startswith('socket.'):raise RuntimeError('no network')
    if event=='subprocess.Popen' and args[0]!='/usr/bin/zstd':raise RuntimeError('unapproved review subprocess')
sys.addaudithook(guard)
xml=prior/'raw/noble.cve.oval.xml'
size,digest=filehash(xml)
assert size==308359039 and digest=='614dd4f13014649af93e31204468cce2c1abac964d0a0611f434fce1287dd899'
print(json.dumps({'check':'actual_expanded_xml_input','bytes':size,'sha256':digest,'pass':True}))
assert sha((root/'REPORT.md').read_bytes())=='33089f15848dc77351dbc91e698bca2911514447d86b722588d47332879be0bb'
manifest=(root/'MANIFEST.sha256').read_bytes()
assert sha(manifest)=='7dce08da5d7f6f6270a280ee480ebac990822e8e475ff059e9daca675e0b0ea9'
entries=[line.split('  ',1) for line in manifest.decode().splitlines()]
for digest,name in entries:
    p=root/name;assert not p.is_symlink() and sha(p.read_bytes())==digest
print(json.dumps({'check':'disposition_manifest','entries':len(entries),'bytes':sum((root/name).stat().st_size for _,name in entries),'pass':True}))
retrievals=[json.loads(line) for line in (root/'retrievals.jsonl').read_text().splitlines()]
assert len(retrievals)==5
for r in retrievals:
    data=(root/r['path']).read_bytes()
    assert r['method']=='GET' and r['status']==200 and len(data)==r['bytes'] and sha(data)==r['sha256']
print(json.dumps({'check':'public_response_anchors','static_gets':len(retrievals),'pass':True}))
inspection=json.loads((root/'retained-inspection.json').read_text())
for r in inspection['repository_inputs']:assert sha((repo/r['path']).read_bytes())==r['sha256']
assert sha(Path('/usr/bin/zstd').read_bytes())==inspection['decompressor_sha256']
metadata_count=0;decompressions=0
for a in inspection['archives']:
    raw=Path(a['archive_path']).read_bytes()
    assert len(raw)==a['archive_bytes'] and sha(raw)==a['archive_sha256'] and raw[:8]==b'!<arch>\n'
    pos=8
    for member in a['ar_members']:
        header=raw[pos:pos+60];pos+=60
        assert header[58:60]==b'`\n'
        name=header[:16].decode().strip().rstrip('/');length=int(header[48:58]);payload=raw[pos:pos+length];pos+=length+length%2
        assert name==member['name'] and len(payload)==member['bytes'] and sha(payload)==member['sha256']
        if not name.endswith('.zst'):continue
        cmd=['/usr/bin/zstd','--decompress','--stdout']
        result=subprocess.run(cmd,input=payload,capture_output=True,timeout=30,env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'})
        recorded=next(r for r in inspection['commands'] if r['stdin_sha256']==sha(payload))
        assert result.returncode==0 and not result.stderr and len(result.stdout)==recorded['stdout_bytes'] and sha(result.stdout)==recorded['stdout_sha256']
        decompressions+=1
        with tarfile.open(fileobj=io.BytesIO(result.stdout),mode='r:') as archive:
            for item in a['selected_metadata']:
                if (item['member']=='./control') != name.startswith('control.tar'):continue
                m=archive.getmember(item['member']);assert m.type.decode()==item['type'] and m.size==item['bytes']
                if m.issym():assert m.linkname==item['link_target'] and item['action']=='record_only_not_followed'
                else:
                    assert m.isfile();data=archive.extractfile(m).read()
                    assert sha(data)==item['sha256'] and data==(root/item['path']).read_bytes()
                    if 'expanded_path' in item:
                        expanded=gzip.decompress(data)
                        assert sha(expanded)==item['expanded_sha256'] and len(expanded)==item['expanded_bytes'] and expanded==(root/item['expanded_path']).read_bytes()
                metadata_count+=1
    assert pos==len(raw)
assert metadata_count==6 and decompressions==6
print(json.dumps({'check':'retained_archive_metadata_chain','archives':len(inspection['archives']),'repository_input_hashes':len(inspection['repository_inputs']),'metadata_records':metadata_count,'zstd_exits_zero':decompressions,'pass':True}))
packaging=json.loads((root/'packaging-inspection.json').read_text())
descriptor=(root/'raw/postgresql-16.dsc').read_bytes();compressed=(root/'raw/debian.tar.xz').read_bytes()
assert sha(descriptor)==packaging['source_descriptor_sha256']
assert b'Version: 16.15-0ubuntu0.24.04.1\n' in descriptor
checksum_block=descriptor.decode().split('Checksums-Sha256:\n',1)[1].split('\nFiles:',1)[0]
checksum_rows=[line.split() for line in checksum_block.splitlines() if line.strip()]
row=next(row for row in checksum_rows if row[2]=='postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz')
assert len(compressed)==int(row[1])==43720 and sha(compressed)==row[0]==packaging['packaging_archive_sha256']
with tarfile.open(fileobj=io.BytesIO(compressed),mode='r:xz') as archive:
    members=archive.getmembers();assert len(members)==packaging['tar_member_count'] and sum(m.size for m in members)==packaging['tar_declared_bytes']
    for record in packaging['selected_records']:
        m=archive.getmember(record['member']);assert m.isfile()
        data=archive.extractfile(m).read();assert len(data)==record['bytes'] and sha(data)==record['sha256'] and data.decode()==record['text']
byname={r['member']:r for r in packaging['selected_records']}
series=[line.strip() for line in byname['debian/patches/series']['text'].splitlines() if line.strip() and not line.startswith('#')]
assert series==packaging['patch_series'] and len(series)==14 and all('debian/patches/'+s in byname for s in series)
assert not any(re.search(r'CVE-2026-6460|type confusion|16\.16',r['text'],re.I) for r in packaging['selected_records'])
source_log=byname['debian/changelog']['text'].encode();retained_log=(root/'raw/retained-libpq5-changelog.Debian').read_bytes()
assert len(source_log)==45711 and len(retained_log)==36427 and source_log!=retained_log and packaging['retained_libpq_changelog_matches_source_bytes'] is False
print(json.dumps({'check':'descriptor_packaging_chain','packaging_bytes':len(compressed),'selected_records':len(packaging['selected_records']),'listed_patches':len(series),'literal_named_fix_hits':0,'source_changelog_bytes':len(source_log),'retained_changelog_bytes':len(retained_log),'changelogs_equal':False,'signature_verified':False,'pass':True}))
prior_record=json.loads((root/'prior-OVAL-record.json').read_text())
predicates=(prior/'selected-predicates.json').read_bytes()
assert sha(predicates)==prior_record['source_sha256']=='d1c3f6bced34eb412e1e3419426bc9d4c3ed1969c3290c496a6fa32ad6d3c8c3'
matching=[r for r in json.loads(predicates)['rows'] if any(ref.get('ref_id')=='CVE-2026-6460' for ref in r['references'])]
assert matching==prior_record['records'] and len(matching)==1 and not matching[0]['predicate']['states']
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,data):
        if data.strip():self.parts.append(data.strip())
texts={}
for label in ['ubuntu-CVE-2026-6460','upstream-CVE-2026-6460','ubuntu-source']:
    parser=Text();parser.feed((root/'raw'/f'{label}.html').read_text());text='\n'.join(parser.parts)+'\n'
    assert text==(root/'raw'/f'{label}.txt').read_text();texts[label]=text
ubuntu=texts['ubuntu-CVE-2026-6460'].split('postgresql-16\n',1)[1].split('postgresql-14\n',1)[0]
assert re.search(r'24\.04\s+LTS\s+noble\s+Needs evaluation',ubuntu)
assert '16\n16.16\n2026-11-12' in texts['upstream-CVE-2026-6460'] and 'core server' in texts['upstream-CVE-2026-6460']
print(json.dumps({'check':'advisory_disposition','prior_oval_records':1,'prior_fixed_predicate':False,'ubuntu_noble_status':'Needs evaluation','upstream_16_fixed':'16.16','upstream_scope':'core server','exact_artifact_fix_status':'UNRESOLVED','dependency_acceptance':'BLOCKED','pass':True}))
assert all(sha((root/name).read_bytes())==digest for digest,name in entries)
print(json.dumps({'check':'review_boundaries','files_modified':0,'network_requests':0,'candidate_executions':0,'frozen_manifest_unchanged':True}))
