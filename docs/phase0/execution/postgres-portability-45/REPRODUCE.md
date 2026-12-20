# Isolated portability observation

Use PowerShell from the checkout after verifying the [WSL-29 prerequisites](../../../../evaluation/dependencies/postgres_controls/WSL.md) and the staged [Native-33 archives](../native-33/REPORT.md). Use only the approved Ubuntu-24.04 lab. Check the pinned [overlay](../../../../eval/manifests/postgresql-portability-45.json) before running. Record only synthetic observations. The last line must agree with the independent expected records in [test_portability_cases.py](../../../../evaluation/dependencies/postgres_controls/test_portability_cases.py). Compare all four fields of each receipt, both roles and cleanup before crediting a result.

## Verify host tools

Compare the existing Ubuntu security index with its signed release. Check the two packages in memory using Windows tar independently of the WSL parser. If Ubuntu replaces the index, retain the original receipt and review any mismatch.

~~~powershell
@'
import hashlib, subprocess
def linux(*args):
    return subprocess.check_output(['wsl.exe','-d','Ubuntu-24.04','-u','raggard','--exec',*args],timeout=30)
def sha(data):
    return hashlib.sha256(data).hexdigest()
prefix='/var/lib/apt/lists/security.ubuntu.com_ubuntu_dists_noble-security'
signed=prefix+'_InRelease'
sig=linux('gpgv','--keyring','/usr/share/keyrings/ubuntu-archive-keyring.gpg','--status-fd','1',signed)
assert b'VALIDSIG F6ECB3762474EDA9D21B7022871920D1991BC93C' in sig
release=linux('cat',signed)
index=linux('cat',prefix+'_main_binary-amd64_Packages')
assert [sha(index).encode(),str(len(index)).encode(),b'main/binary-amd64/Packages'] in [line.split() for line in release.splitlines()]
print(sha(release),sha(index))
def extract(data,member):
    return subprocess.check_output(['tar.exe','-xOf','-',member],input=data,timeout=15)
for package,version,member in [('dpkg','1.22.6ubuntu6.7','/usr/bin/dpkg-deb'),('python3.12-minimal','3.12.3-1ubuntu0.19','/usr/bin/python3.12')]:
    [para]=[s for s in index.decode().split('\n\n') if s.startswith('Package: '+package+'\n') and '\nVersion: '+version+'\n' in s]
    fields=dict(s.split(': ',1) for s in para.splitlines() if s and s[0]!=' ' and ': ' in s)
    deb=linux('curl','-fsS','--max-time','20','https://security.ubuntu.com/ubuntu/'+fields['Filename'])
    assert sha(deb)==fields['SHA256'] and len(deb)==int(fields['Size'])
    binary=extract(extract(deb,'data.tar.*'),'.'+member)
    assert binary==linux('cat',member)
    print(package,version,sha(deb),len(binary),sha(binary))
'@ | python -I -B -S -
~~~

## Run the isolated test

~~~powershell
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
$probe = @'
from pathlib import Path
import hashlib, json, os, sys, subprocess, tarfile, shutil, ctypes, io
os.umask(0o077)
lab = Path('/home/raggard/pg29')
tmp = Path('/tmp')
native = Path('docs/phase0/execution/native-33/host')
def lf(p):
    return p.read_bytes().replace(b'\r\n',b'\n')
def checked(path, pin):
    raw=lf(path)
    assert hashlib.sha256(raw).hexdigest()==pin
    return json.loads(raw)
rule=checked(Path('eval/manifests/postgresql-portability-45.json'),'bf3a624d390a25f8665abd1f8f0941b32878da464ff87b0f60675eec97567d83')
obs=checked(native.parents[1]/'postgres-portability-44/preflight.json',rule['host_sha256'])
host=checked(native/'inventory.json',rule['inventory_sha256'])['host_elf']
arcs=checked(native/'replacements.json',rule['archives_sha256'])['security_replacements']
runs=checked(native.parents[1]/'postgres-wsl-29/runs.json',rule['runs_sha256'])['runs']
profile = Path('eval/manifests/postgresql-wsl.json')
archives = Path(sys.argv[3])
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
files=checked(profile,rule['base_sha256'])['files']
def verify():
    assert len(files)==26 and all(digest(lab/name)==rec['output'] for name,rec in files.items())
    assert digest(lab/'wsl29-inputs.tar.gz')=='84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da'
    assert digest(Path('/usr/bin/dpkg-deb'))==rule['parser_sha256']
    assert len(host)==49 and {p:digest(Path(p)) for p in host}==obs['observed_host']
    assert digest(Path('/usr/bin/python3.12'))==obs['observed_python']
    assert Path('/usr/bin/python3.12').stat().st_size==8014048
    assert sys.version=='3.12.3 (main, Dec 15 2026, 18:28:39) [GCC 13.3.0]'
    assert len(arcs)==18 and all(digest(archives/(a['name']+'.deb'))==a['sha256'] for a in arcs)
verify()
if sys.argv[1]=='check':
    print('original lab, profile, host and archives verified')
    sys.exit(0)
assert Path('/proc/self/uid_map').read_text().split()==['0','999','1']
assert Path('/proc/self/gid_map').read_text().split()==['0','989','1']
assert os.readlink('/proc/self/ns/mnt')!=os.readlink('/proc/%d/ns/mnt'%os.getppid()) or sys.argv[1]!=os.readlink('/proc/self/ns/mnt')
assert sys.argv[1]!=os.readlink('/proc/self/ns/mnt')
assert all('shared:' not in l for l in Path('/proc/self/mountinfo').read_text().splitlines() if l.split()[4] in ('/','/tmp'))
libc=ctypes.CDLL(None,use_errno=True)
def mount(src,dst,typ=None,flags=4096,data=None):
    if libc.mount(os.fsencode(src),os.fsencode(dst),typ,flags,data):
        raise OSError(ctypes.get_errno(),str(dst))
mount('tmpfs',tmp,b'tmpfs',6,b'size=2G,mode=0700')
private=tmp/'private'
shutil.copytree(lab,private,symlinks=True)
mount(private,lab)
assert tmp.stat().st_dev==lab.stat().st_dev and lab.samefile(private)
verify()
for name in ['local-01','profile-03','namespace-04','index-13']:
    (tmp/('raggard-pg-'+name)).mkdir(mode=0o700)
subprocess.run(['/usr/bin/tar','--no-same-owner','--keep-old-files','-xzpf',lab/'wsl29-inputs.tar.gz','-C',tmp],timeout=30,check=True)
binds={}
for a in arcs:
    archive=archives/(a['name']+'.deb')
    assert digest(archive)==a['sha256']
    if not a['matches']: continue
    raw=subprocess.check_output(['/usr/bin/dpkg-deb','--fsys-tarfile',archive],timeout=20)
    with tarfile.open(fileobj=io.BytesIO(raw)) as f:
        for k,v in a['matches'].items():
            item=f.getmember(v['path'])
            assert item.isfile()
            obj=tmp/k
            with obj.open('xb') as out: out.write(f.extractfile(item).read())
            obj.chmod(0o700)
            dest=(Path('/usr/lib/x86_64-linux-gnu')/k).resolve(strict=True)
            assert host[str(dest)]['package']==a['name'] and digest(obj)==v['sha256']
            binds[dest]=obj
assert len(binds)==26
assert all(obs['observed_host'][p]==(digest(binds[Path(p)]) if Path(p) in binds else v['sha256']) for p,v in host.items())
for dest,obj in binds.items(): mount(obj,dest)
assert all(digest(Path(p))==(digest(binds[Path(p)]) if Path(p) in binds else v['sha256']) for p,v in host.items())
print('49 host paths verified, 26 staged replacements, 26 lab files verified',flush=True)
import socket
assert sys.argv[2] != os.readlink('/proc/self/ns/net')
assert socket.if_nameindex() == [(1,'lo')]
for name in ['raggard-resume-02','raggard-pg-index-14']:
    (tmp/name).mkdir(mode=0o700,exist_ok=True)
    assert (tmp/name).stat().st_mode & 0o777 == 0o700
cmd = ['/usr/bin/unshare','--map-user=999','--map-group=989','--fork','--pid','--mount-proc','--kill-child','env','-i','PATH=/usr/bin:/bin','LANG=C.UTF-8','/usr/bin/python3.12','-I','-B','-S']
entry=Path('evaluation/dependencies/postgres_controls/namespace.py')
import textwrap
fixture=lf(entry.with_name('checkpoint_cases.py'))
port=lf(entry.with_name('portability_cases.py'))
prior=native.parents[1]/'postgres-checkpoint-39/REPORT.md'
glue=lf(prior).split(b"addition += b'''",1)[1].split(b"'''",1)[0]
extra=lf(native.parents[1]/'postgres-portability-44/REPORT.md').split(b'extra = b"""',1)[1].split(b'"""',1)[0]
addition=textwrap.indent(fixture.decode(),'    ').encode()+b'\n'+glue
anchor=b"    identity = server_identity(verified, binding)\n"
derived=(lab/entry).read_bytes().replace(anchor,anchor+addition)
assert hashlib.sha256(derived).hexdigest()=='7a45f53cf98c445b1a363ef818c2a0a87a724aa4955bd6163d4d00e7ee2d4791'
anchor=b'def run_matrix(run):\n'
candidate=derived.replace(anchor,port+b'\n\n'+anchor).replace(addition,addition+extra)
def project(data, spec):
    assert hashlib.sha256(data).hexdigest()==spec['input']
    for old,new in spec['replace'].items():
        data=data.replace(old.encode(),new.encode())
    assert hashlib.sha256(data).hexdigest()==spec['output']
    return data
script=entry.with_name('portability45.py')
with (lab/script).open('xb') as destination:
    destination.write(project(candidate,rule['script']))
assert len(rule['files'])==12
for name,spec in rule['files'].items():
    path=lab/name
    assert files[name]['output']==spec['input']
    assert path.resolve(strict=True)==path and path.stat().st_dev==tmp.stat().st_dev
    path.write_bytes(project(path.read_bytes(),spec))
assert all(digest(lab/k)==rule['files'].get(k,v)['output'] for k,v in files.items())
assert digest(lab/script)==rule['script']['output']
identity="""import os,socket
assert os.getuid()==999 and os.getgid()==989 and os.getpid()==1
assert int(open('/proc/self/status').read().split('CapEff:')[1].split()[0],16)==0
assert socket.if_nameindex()==[(1,'lo')]
"""
subprocess.run(cmd+['-c',identity],cwd=lab,timeout=5,check=True)
for key in ['driver-pre','ns-pre','index-pre']:
    argv=runs[key]['command']
    assert argv[:4]==cmd[-4:] and argv[-1]=='--preflight-only'
    pre=subprocess.run(cmd+argv[4:],cwd=lab,capture_output=True,timeout=30)
    assert pre.returncode==0,(key,pre.stderr[-300:])
    print(key,'passed',flush=True)
run=tmp/'raggard-resume-02/pgdg16-namespace-portability45'
supervisor=identity+"""
import sys
pid=os.fork()
if pid==0:
    os.execv('/usr/bin/python3.12',['/usr/bin/python3.12','-I','-B','-S',*sys.argv[1:]])
while True:
    child,status=os.wait()
    if child==pid:
        sys.exit(os.waitstatus_to_exitcode(status))
    print(child,status,flush=True)
"""
result=subprocess.run(cmd+['-c',supervisor,str(script),'--run',str(run)],cwd=lab,capture_output=True,timeout=130)
assert (run/'evidence.json').exists(),result.stderr[-300:]
evidence=json.loads((run/'evidence.json').read_bytes())
assert result.returncode==0 and evidence['status']=='passed',(result.returncode,evidence.get('error',{}).get('type'),evidence.get('cleanup_error',{}).get('type'),evidence.get('shutdown'),evidence.get('matrix_result',{}).get('tests_run'))
assert len(evidence['shutdown'])==6 and all(evidence['shutdown'].values())
postmaster=evidence['owned_postmaster']['pid']
assert result.stdout.splitlines().count(f'{postmaster} 0'.encode())==1
mat=evidence['matrix_result']
assert mat['successful'] and mat['tests_run']==128 and not mat['skipped']
lines=(run/'matrix.stdout').read_text().splitlines()
def unique(prefix):
    [row]=[json.loads(l[len(prefix):]) for l in lines if l.startswith(prefix)]
    return row
receipt={k:evidence[k] for k in ('status','client','namespace','bounds','server','shutdown','matrix_result','started_utc','dependency_acceptance')}
receipt.update(reaped_postmaster=postmaster,exit_status=0,
    checkpoints=unique('CHECKPOINT39 '),records=unique('PORTABILITY44 '),
    evidence_sha256=digest(run/'evidence.json'),matrix_sha256=digest(run/'matrix.stdout'),
    script_sha256=digest(lab/script))
print(json.dumps(receipt,sort_keys=True))
'@
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
