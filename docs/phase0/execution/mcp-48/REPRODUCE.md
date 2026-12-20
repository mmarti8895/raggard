# Reproduce MCP-48

Run in PowerShell 7 at the repository root with Ubuntu-24.04 WSL and its unprivileged raggard user, the [28 archived wheels](../mcp-closure-46/wheels.json), the reviewed [host interpreter](../postgres-portability-45/REPORT.md) and the cached Windows coverage 7.18.0 tool. The probe runs in a temporary filesystem, network and PID namespace. It reads only verified wheel bytes and uses Python coverage in pure mode. No package installation is needed.

~~~powershell
$ErrorActionPreference='Stop'
python -B -m unittest evaluation.dependencies.test_mcp_closure
if($LASTEXITCODE){throw 'Lock or fixture drift'}
$cov=(uvx --offline coverage debug sys | Select-String 'coverage_module:').Line.Split(': ',2)[1].Trim()
$lib = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a (Split-Path (Split-Path $cov))
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-inventory32"
@'
import hashlib, io, json, os, socket, subprocess, sys, zipfile
from pathlib import Path
os.umask(0o077)
assert Path('/proc/self/uid_map').read_text().split()==['0','999','1']
assert Path('/proc/self/gid_map').read_text().split()==['0','989','1']
assert os.readlink('/proc/self/ns/mnt')!=sys.argv[3]
assert os.readlink('/proc/self/ns/net')!=sys.argv[4]
assert socket.if_nameindex()==[(1,'lo')]
assert all('shared:' not in s for s in Path('/proc/self/mountinfo').read_text().splitlines() if s.split()[4] in ('/','/tmp'))
assert hashlib.sha256(Path('/usr/bin/python3.12').read_bytes()).hexdigest()=='665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a'
subprocess.run(['/usr/bin/mount','-t','tmpfs','-o','size=256m,nodev,nosuid,mode=0700','tmpfs','/tmp'],timeout=5,check=True)
root=Path('/tmp/wheels')
root.mkdir(mode=0o700)
pins=Path('docs/phase0/execution/mcp-closure-46/wheels.json').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(pins).hexdigest()=='699f0cf7b494b443eb1d0851a06a5e59cb9b205be08bef9770ee67f4915e2ad9'
for filename,digest in json.loads(pins).items():
    data=(Path(sys.argv[1])/filename).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    with zipfile.ZipFile(io.BytesIO(data)) as wheel:
        for info in wheel.infolist():
            target=root/info.filename
            assert target.resolve().is_relative_to(root) and target.suffix!='.pth'
            if not info.is_dir():
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('xb') as out:
                    out.write(wheel.read(info))
source=Path('evaluation/dependencies/mcp_qualification/probe.py').read_bytes().replace(b'\r\n',b'\n')
Path('/tmp/probe.py').write_bytes(source)
assert hashlib.sha256(source).hexdigest()=='6643f828cd571aa4a9ec04a7fd4b63099329fe678a1bf2e443b1053325319165'
print('probe',hashlib.sha256(source).hexdigest(),flush=True)
child=r"""
import logging, os, resource, socket, sys, unittest
assert os.getuid()==999 and os.getgid()==989 and os.getpid()==1
assert int(open('/proc/self/status').read().split('CapEff:')[1].split()[0],16)==0
assert socket.if_nameindex()==[(1,'lo')]
for key,limit in [(resource.RLIMIT_CPU,30),(resource.RLIMIT_AS,1073741824),
                  (resource.RLIMIT_NOFILE,128),(resource.RLIMIT_NPROC,64),
                  (resource.RLIMIT_FSIZE,1048576),(resource.RLIMIT_CORE,0)]:
    resource.setrlimit(key,(limit,limit))
sys.path.append(sys.argv[1])
import coverage
assert coverage.__version__=='7.18.0'
sys.path.pop()
cov=coverage.Coverage(branch=True,timid=True,data_file=None,include=['/tmp/probe.py'],config_file=False)
logging.disable(logging.CRITICAL)
def deny(event,args):
    if event in {'socket.connect','socket.bind','socket.getaddrinfo','subprocess.Popen','os.system'}:
        raise RuntimeError('Network and external processes disabled')
sys.addaudithook(deny)
sys.path.extend(['/tmp/wheels','/tmp'])
cov.start()
import probe
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(probe))
cov.stop()
percentage=cov.report(show_missing=True)
assert result.wasSuccessful() and result.testsRun==2 and not result.skipped and percentage==100
"""
cmd=['/usr/bin/unshare','--map-user=999','--map-group=989','--fork','--pid','--mount-proc','--kill-child',
     '/usr/bin/env','-i','PATH=/usr/bin:/bin','LANG=C.UTF-8','/usr/bin/python3.12','-I','-B','-S','-c',child,sys.argv[2]]
result=subprocess.run(cmd,cwd='/tmp',timeout=45)
sys.exit(result.returncode)
'@ | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 90 /usr/bin/python3.12 -I -B -S -c "import os,sys;os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',*sys.argv[1:],os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net')])" "$archive" "$lib"
if($LASTEXITCODE){throw 'MCP experiment failed'}
~~~

## Source checks

Use the same checkout and archived wheels. The type checker examines this fixture against the wheel sources. It uses mypy's bundled typing_extensions definition to avoid shadowing the standard stubs. Diagnostics for imported packages are outside this check.

~~~powershell
uvx --offline ruff check evaluation/dependencies/mcp_qualification/probe.py
uvx --offline ruff format --check evaluation/dependencies/mcp_qualification/probe.py
@'
import hashlib, json, os, subprocess, tempfile, zipfile, io
from pathlib import Path
archive=Path(os.environ["LOCALAPPDATA"])/"Raggard/qualification/native-33/rg-inventory32"
pins=Path("docs/phase0/execution/mcp-closure-46/wheels.json").read_bytes().replace(b"\r\n",b"\n")
assert hashlib.sha256(pins).hexdigest()=="699f0cf7b494b443eb1d0851a06a5e59cb9b205be08bef9770ee67f4915e2ad9"
with tempfile.TemporaryDirectory() as td:
    for file,digest in json.loads(pins).items():
        raw=(archive/file).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        with zipfile.ZipFile(io.BytesIO(raw)) as wheel:
            for name in wheel.namelist():
                if name!="typing_extensions.py" and name.endswith((".py",".pyi","py.typed")):
                    wheel.extract(name,td)
    cfg = Path(td)/"mypy.ini"
    cfg.write_text("[mypy]\nfollow_imports = silent\nfollow_imports_for_stubs = True\n")
    result=subprocess.run(["uvx","--offline","--python","3.13","mypy==1.18.2","--cache-dir",os.path.join(os.environ["TEMP"],"rg48-mypy"),"--explicit-package-bases","--config-file",str(cfg),"--check-untyped-defs","evaluation/dependencies/mcp_qualification/probe.py"],env=dict(os.environ,MYPYPATH=td),timeout=90)
    raise SystemExit(result.returncode)
'@ | python -I -B -S -
~~~
