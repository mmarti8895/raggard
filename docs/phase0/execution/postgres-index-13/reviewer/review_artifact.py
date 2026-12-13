import gzip, hashlib, io, json, os, stat, subprocess, tarfile, zipfile
from pathlib import Path, PurePosixPath

root=Path('/tmp/raggard-pg-index-13')
repo=Path('/home/mars/Desktop/projects/raggard')
out=root/'reviewer'
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
prior=read(root/'evidence.json')
for item in prior['chain_hash_checks']:
    b=Path(item['path']).read_bytes()
    assert len(b)==item['size'] and sha(b)==item['historical_manifest_sha256']
meta=repo/'docs/phase0/execution/postgres-local-01/metadata'
gpg=subprocess.run(['/usr/bin/gpgv','--status-fd','1','--keyring',str(meta/'pgdg.gpg'),str(meta/'InRelease')],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
assert gpg.returncode==0 and b'VALIDSIG B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8 ' in gpg.stdout
(out/'gpgv.stdout').write_bytes(gpg.stdout); (out/'gpgv.stderr').write_bytes(gpg.stderr)
index=(meta/'main-Packages.gz').read_bytes()
assert (f' {sha(index)} {len(index)} main/binary-amd64/Packages.gz') in (meta/'InRelease').read_text()
candidates=[]
for section in gzip.decompress(index).decode().split('\n\n'):
    fields={line.split(': ',1)[0]:line.split(': ',1)[1] for line in section.splitlines() if ': ' in line and not line.startswith(' ')}
    if fields.get('Package')=='postgresql-16-pgvector' and fields.get('Version')=='0.8.7-2.pgdg24.04+1' and fields.get('Architecture')=='amd64': candidates.append(fields)
assert len(candidates)==1
c=candidates[0]; deb=root/Path(c['Filename']).name
b=deb.read_bytes(); assert len(b)==int(c['Size'])==269092 and sha(b)==c['SHA256']=='8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2'
inventory=read(root/'archive-inventory.json')
section_counts={}; notices={}; decoded={}; payloads={}
for section, arg in [('payload','--fsys-tarfile'),('control','--ctrl-tarfile')]:
    proc=subprocess.run(['/usr/bin/dpkg-deb',arg,str(deb)],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
    assert proc.returncode==0 and not proc.stderr and len(proc.stdout)<1000000
    expected=inventory['sections'][section]
    assert len(proc.stdout)==expected['tar_bytes']
    members=[]
    with tarfile.open(fileobj=io.BytesIO(proc.stdout),mode='r:') as tf:
        for ti in tf:
            name=ti.name.removeprefix('./').rstrip('/') or '.'
            assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
            assert ti.isfile() or ti.isdir()
            assert not ti.mode&0o7000
            row={'name':name,'size':ti.size,'mode':oct(ti.mode),'type':'file' if ti.isfile() else 'directory'}
            if ti.isfile():
                data=tf.extractfile(ti).read(); row['sha256']=sha(data); payloads[(section,name)]=data
            members.append(row)
    assert len({r['name'] for r in members})==len(members)
    projected=[{k:v for k,v in r.items() if k in ('name','size','mode','type','sha256')} for r in expected['members']]
    assert members==projected
    section_counts[section]=len(members)
assert section_counts=={'payload':91,'control':3}
assert set(name for section,name in payloads if section=='control')=={'control','md5sums'}
control=payloads['control','control'].decode()
for k in ('Package','Version','Architecture','Depends','Breaks'):
    assert f'{k}: {c[k]}\n' in control
for name in ('copyright','changelog.Debian.gz','README.md.gz'):
    data=payloads['payload','usr/share/doc/postgresql-16-pgvector/'+name]
    (out/name).write_bytes(data); notices[name]=sha(data)
    if name.endswith('.gz'): decoded[name]=gzip.decompress(data).decode()
assert b'provided that the above copyright notice' in payloads['payload','usr/share/doc/postgresql-16-pgvector/copyright']
vector=payloads['payload','usr/lib/postgresql/16/lib/vector.so']
copy=root/'vector-payload.so'
assert copy.read_bytes()==vector and stat.S_IMODE(copy.stat().st_mode)==0o600
elf=subprocess.run(['/usr/bin/readelf','--wide','-h','-d','-V',str(copy)],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
assert elf.returncode==0
(out/'readelf.txt').write_bytes(elf.stdout)
native=elf.stdout.decode()
assert 'ELF64' in native and 'Advanced Micro Devices X86-64' in native
needed=[line.strip() for line in native.splitlines() if '(NEEDED)' in line]
assert len(needed)==1 and '[libc.so.6]' in needed[0]
assert '(RPATH)' not in native and '(RUNPATH)' not in native
versions=sorted(set(__import__('re').findall(r'Name: (GLIBC_[0-9.]+)',native)))
wheel=Path(prior['adapter_wheel']['path']); assert sha(wheel.read_bytes())==prior['adapter_selection']['sha256']
with zipfile.ZipFile(wheel) as z:
    for row in prior['source_byte_correspondence']:
        assert z.read(row['wheel_member'])==Path(row['installed']['path']).read_bytes()
        assert sha(z.read(row['wheel_member']))==row['wheel_member_sha256']
source_pins=read('/tmp/raggard-pg-namespace-12/reviewer/actual-audit.json')['source_hashes']
for name,expected in source_pins.items():
    p=Path(name) if name.startswith('/') else repo/name
    assert sha(p.read_bytes())==expected,p
report={'status':'PASS read-only exact artifact and selected source correspondence','archive':{'filename':deb.name,'sha256':sha(b),'bytes':len(b)},'fresh_gpgv_exit':gpg.returncode,'fingerprint':'B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8','index_sha256':sha(index),'section_counts':section_counts,'member_policy':'All actual members match recorded names/types/modes/sizes/file SHA256; no links/devices or maintainer scripts; no setuid/setgid/sticky payload members. No extraction or code execution.','notice_files':notices,'vector_control':payloads['payload','usr/share/postgresql/16/extension/vector.control'].decode(),'native_static':{'sha256':sha(vector),'needed':['libc.so.6'],'glibc_versions':versions,'rpath':False,'runpath':False,'inspection_only':True},'selected_source_and_prior_pins_unchanged':True,'inputs':{p.name:sha(p.read_bytes()) for p in (root/'proposed-contract.md',root/'REPORT.md',root/'archive-inventory.json',root/'evidence.json')},'scope':'Standard library data verification plus trusted host gpgv/dpkg-deb/readelf parsers. No dependency import, extension loading, server startup, installation, build or test replay.'}
(out/'artifact-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
