# Compare the exported document schema in PowerShell 7

Use the existing [reviewed WSL profile](../postgres-portability-45/REPRODUCE.md) and the [Document-47 prerequisites](../document-portability-47/REPRODUCE.md). Run from the repository root. Compare the last JSON line to [the saved result](observations.json). The script reads the two pinned synthetic documents and the selected wheels in the same isolated profile. It starts no database or model server. The invalid reference is an inert string passed to the document field validator. No schema loader or external resolver runs.

~~~powershell
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
$prior = [IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-portability-45/REPRODUCE.md")).Replace("`r`n","`n")
$pin = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($prior)))
if ($pin -ne 'fb5fd6ce559abcefa26c04e2b8e4164f56a0f1a1ed6a9efdbd105c0087908040') {throw 'Unexpected isolation procedure'}
$start = $prior.IndexOf("from pathlib import Path`nimport hashlib")
$end = $prior.IndexOf('for key in [',$start)
$probe = $prior.Substring($start,$end-$start) + @'
module=lf(Path('evaluation/dependencies/document_portability.py'))
assert hashlib.sha256(module).hexdigest()=='ac3c7bb859106bc7cdfec561c91b42d35ee5097175b1539a811e8ffa6682c0aa'
previous=checked(native.parents[1]/'document-portability-47/observations.json','11b0482a5745467ece58fa0a06acfcd38a86d4a64c1aacb6bda7aa14700a9e46')
child=identity+module.decode()+r'''
import importlib.metadata, resource, runpy, sys
from pathlib import Path
for which,bound in [(resource.RLIMIT_FSIZE,268435456),(resource.RLIMIT_CPU,30),
                    (resource.RLIMIT_AS,1073741824),(resource.RLIMIT_NOFILE,256),
                    (resource.RLIMIT_NPROC,64),(resource.RLIMIT_CORE,0)]:
    resource.setrlimit(which,(bound,bound))
profile=runpy.run_path("evaluation/dependencies/postgres_controls/namespace.py")
run=profile["RunPaths"].from_path(Path("/tmp/raggard-resume-02/pgdg16-namespace-schema52"))
verified,_=profile["verify_namespace"](run)
guard=profile["BootstrapGuard"]()
sys.addaudithook(guard)
guard.check()
sys.path.append(str(verified.site))
import pydantic,pydantic_core
versions={name:importlib.metadata.version(name) for name in ("pydantic","pydantic-core")}
assert versions=={"pydantic":"2.14.4","pydantic-core":"2.50.5"}
for module in (pydantic,pydantic_core):
    assert Path(module.__file__).resolve().is_relative_to(verified.site)
class Notes(pydantic.BaseModel,strict=True,extra="forbid"):
    labels:list[str]=pydantic.Field(alias="a/b~c")
class Document(pydantic.BaseModel,strict=True,extra="forbid"):
    notes:Notes
    owner:str
    revision:str
    source:str
    span:list[int]=pydantic.Field(min_length=2,max_length=2)
    text:str
schema=Document.model_json_schema(by_alias=True)
def encode(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def candidate(raw,key,grants):
    if len(raw)>512:
        raise ValueError("size")
    if grants.get(key)!=hashlib.sha256(raw).hexdigest():
        raise PermissionError("grant")
    document=Document.model_validate_json(raw)
    if (document.owner,document.source,document.revision)!=key:
        raise ValueError("scope")
    restored=encode(document.model_dump(mode="json",by_alias=True))
    if raw!=restored:
        raise ValueError("canonical")
    start,end=document.span
    text=document.text.encode()
    if not 0<=start<end<=len(text):
        raise ValueError("span")
    return restored,text[start:end].decode()
rows=[]
for owner,entry in zip(("rg_alpha","rg_bravo"), json.load(sys.stdin),strict=True):
    key=(owner,owner+"-guide","v3")
    raw=bytes.fromhex(entry)
    grants={key:hashlib.sha256(raw).hexdigest()}
    restored,excerpt=candidate(raw,key,grants)
    assert replay(restored,key,grants)==excerpt=="Caf\u00e9 opens now."
    doc=json.loads(raw)
    trials={
        "duplicate":b'{"owner":"prior",'+raw[1:],
        "nested_duplicate":raw.replace(b'{"a/b~c":',b'{"a/b~c":[],"a/b~c":'),
        "unknown":encode(dict(doc,other=0)),
        "alias":encode(dict(doc,notes={"labels":["checked","current"]})),
        "coercion":encode(dict(doc,span=["8",24])),
        "bool":encode(dict(doc,span=[True,24])),
        "depth":encode(dict(doc,notes={"a/b~c":[[["extra"]]]})),
        "remote":encode(dict(doc,notes={"$ref":"https://example.invalid/notes"})),
        "size":encode(dict(doc,text="x"*513)),
        "ordering":json.dumps(dict(reversed(list(doc.items()))),ensure_ascii=False,separators=(",",":")).encode(),
        "span_length":encode(dict(doc,span=[8,24,25])),
        "wrong_scope":encode(dict(doc,owner="unrelated")),
        "revoked":raw}
    rejected={}
    for name,trial in trials.items():
        allowed={} if name=="revoked" else {key:hashlib.sha256(trial).hexdigest()}
        rejected[name]=[]
        for reader in (candidate,replay):
            try:
                reader(trial,key,allowed)
            except (ValueError,TypeError,PermissionError):
                rejected[name].append("rejected")
            else:
                raise AssertionError((name,reader.__name__))
    rows.append(dict(roundtrip=restored.hex(),excerpt=excerpt,rejections=rejected))
guard.check()
print(json.dumps(dict(versions=versions,schema=schema,cases=rows)))
'''
out=subprocess.run(cmd+['-c',child],input=json.dumps(previous['records']).encode(),
                   cwd=lab,capture_output=True,timeout=45)
assert out.returncode==0,out.stderr[-350:]
receipt=json.loads(out.stdout)
receipt['child_sha256']=hashlib.sha256(child.encode()).hexdigest()
receipt['input_sha256']='11b0482a5745467ece58fa0a06acfcd38a86d4a64c1aacb6bda7aa14700a9e46'
print(json.dumps(receipt))
'@
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
