# Compare the local runtime identities

Use PowerShell 7, the original Windows x64 Node installation, the [existing staged files](../assets-49/REPRODUCE.md) and the unchanged Ubuntu-24.04 WSL profile with readelf. Set RAGGARD_TEST_RUNTIME to the approved absolute Linux staging directory. The comparison reads native metadata without executing the model server. It reads the Node release as an archive and performs no source build.

For a missing source archive, first compare the release hashes with [the published list](https://nodejs.org/dist/v24.14.0/SHASUMS256.txt). The only download is the release source. Retain any existing copy and fail on drift.

~~~powershell
$target=Join-Path $env:LOCALAPPDATA 'Raggard/qualification/assets-49b'
[void][IO.Directory]::CreateDirectory($target)
$file=Join-Path $target 'node-v24.14.0.tar.xz'
if(!(Test-Path -LiteralPath $file)){
    Invoke-WebRequest https://nodejs.org/dist/v24.14.0/node-v24.14.0.tar.xz -TimeoutSec 90 -OutFile $file
}
if((Get-FileHash $file).Hash -ne '9fe025ef4028aba95d16e7810518bf4a5e8abfb0bdc07d8a3fdbb0afd538d77f'){throw 'Source mismatch'}
~~~

The offline comparison expects this exact machine snapshot. A changed kernel, CPU or memory configuration also requires review. Run from the checkout root.

~~~powershell
@'
import hashlib,json,os,subprocess,tarfile,shutil
from pathlib import Path
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
base=Path(os.environ["LOCALAPPDATA"])/"Raggard"
exe=Path(shutil.which("node.exe"))
archive=base/"qualification/assets-49b/node-v24.14.0.tar.xz"
node=dict(binary=digest(exe),source=digest(archive))
assert node["binary"]=="63c259c81e5d472b5f11c8d506070130cb04a1ecf84b80377a34ed6ec9048088"
assert node["source"]=="9fe025ef4028aba95d16e7810518bf4a5e8abfb0bdc07d8a3fdbb0afd538d77f"
with tarfile.open(archive,"r|xz") as t:
    for item in t:
        if item.name=="node-v24.14.0/LICENSE" and item.isfile():
            node["license"]=hashlib.sha256(t.extractfile(item).read()).hexdigest()
            break
command="JSON.stringify({versions:process.versions,platform:[process.platform,process.arch]})"
node.update(json.loads(subprocess.check_output([exe,"--no-addons","-p",command],
    env={"SYSTEMROOT":os.environ["SYSTEMROOT"]},timeout=10)))
bom=json.loads(Path("docs/phase0/execution/assets-49/models.cdx.json").read_bytes())
llama,=[c for c in bom["components"] if c["name"].endswith(".tar.gz")]
bundle=base/"cw7"/llama["name"]
assert digest(bundle)==llama["hashes"][0]["content"]
with tarfile.open(bundle) as t:
    members={Path(m.name).name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}
script=r"""
from pathlib import Path
import hashlib,json,re,sys,subprocess
def query(*args):
    return subprocess.check_output(args,env={"LC_ALL":"C","PATH":"/usr/bin"},timeout=5,text=True)
stage=Path(sys.argv[1]).resolve(strict=True)
bundle=stage/"llama-b13368"
lib=Path("usr/lib/x86_64-linux-gnu")
system=Path("/")/lib
pending={"python3.12","llama-server"} | {p.name for p in bundle.glob("libggml-cpu-*.so")}
files={}
while pending:
    name=pending.pop()
    assert Path(name).name==name
    if name=="python3.12":
        parent=Path("/usr/bin")
    elif name=="libgomp.so.1":
        parent=stage/"lib"/lib
    elif (bundle/name).exists():
        parent=bundle
    else:
        parent=system
    path=(parent/name).resolve(strict=True)
    assert path.parent==parent
    if parent==bundle:
        origin="b13368"
    elif parent==stage/"lib"/lib:
        origin="libgomp1 (staged)"
    else:
        owner=query("dpkg-query","-S",str(path)).strip().split(": ")[0]
        origin=query("dpkg-query","-W","-f=" + chr(36)+"{binary:Package} " + chr(36)+"{Version}",owner)
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    data=query("readelf","-d",str(path))
    assert "(RPATH)" not in data and hashlib.sha256(path.read_bytes()).hexdigest()==sha
    needs=re.findall(r"\(NEEDED\).*?\[(.*?)\]",data)
    assert len(needs)==data.count("(NEEDED)")
    files[name]=dict(origin=origin,file=path.name,sha256=sha,needs=needs,
        runpath=re.findall(r"\(RUNPATH\).*?\[(.*?)\]",data))
    pending.update(set(needs)-files.keys())
mem=int(Path("/proc/meminfo").read_text().splitlines()[0].split()[1])
print(json.dumps(dict(files=files,os=query("lsb_release","-ds").strip(),
    kernel=query("uname","-r").strip(),cpus=int(query("nproc")),mem_kib=mem)))
"""
linux=json.loads(subprocess.check_output(["wsl.exe","-d","Ubuntu-24.04","-u","raggard",
    "--exec","/usr/bin/python3.12","-I","-S","-B","-",os.environ["RAGGARD_TEST_RUNTIME"]],
    input=script.encode(),timeout=45))
for record in linux["files"].values():
    if record["origin"]=="b13368":
        assert members[record["file"]]==record["sha256"]
payload=(json.dumps(dict(node=node,linux=linux),indent=2,sort_keys=True)+"\n").encode()
print(hashlib.sha256(payload).hexdigest())
assert json.loads(payload)==json.loads(Path("docs/phase0/execution/assets-49b/host.json").read_bytes())
'@ | python -I -B -
if($LASTEXITCODE){throw 'Receipt mismatch'}
~~~

For the portable regression run, only the repository and cached development tools are required.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg50.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_recovery.py','evaluation/dependencies/test_assets49.py','evaluation/dependencies/test_assets49a.py','evaluation/dependencies/test_assets49b.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg50-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.test_assets49 evaluation.dependencies.test_assets49a evaluation.dependencies.test_assets49b evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_document_portability
uvx --offline coverage report --include='*test_recovery.py,*test_assets49*.py' -m --fail-under=100
~~~
