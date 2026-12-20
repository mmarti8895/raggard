# Repeat the local inventory checks

Run in PowerShell from the checkout. No model server is needed. The first block reads only repository data and uses the offline tool cache.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP rg49.coverage
$test='evaluation/dependencies/test_assets49.py'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.test_assets49
uvx --offline coverage report --include='*test_assets49.py' -m --fail-under=100
uvx --offline ruff format --check $test
uvx --offline ruff check $test
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg49-mypy" --explicit-package-bases --check-untyped-defs $test
@'
from evaluation.dependencies.test_assets49 import LocalModelInventory
t=LocalModelInventory()
t.setUp()
first,second=t.bom["components"][:2]
first["hashes"],second["hashes"]=second["hashes"],first["hashes"]
with t.assertRaises(AssertionError):
    t.test_four_downloads()
t.setUp()
t.bom["components"][1]["properties"].pop()
with t.assertRaises(AssertionError):
    t.test_notices_and_runtime_members()
print("Rejected swapped hashes and absent Qwen license digest")
'@ | python -B -
~~~

## Compare the staged files

Use the [verified Ubuntu staging directory](../../../../nexus/README.md#offline-generator-check) as `RAGGARD_TEST_RUNTIME`. The measured host used WSL Ubuntu-24.04 with the existing raggard user, Windows tar, the default npm cache, the installed Nexus tokenizer package and retained CW7 downloads. During worktree review the installed tokenizer directory came from the original checkout at the same base. A missing cache is a missing input. This check downloads nothing.

~~~powershell
@'
import hashlib, json, os, subprocess, tarfile
from pathlib import Path

def run(*args, data=None):
    return subprocess.check_output(args,input=data,timeout=45)
def sha(data):
    return hashlib.sha256(data).hexdigest()
base=Path(os.environ["LOCALAPPDATA"])
runtime=base/"Raggard/cw7"
stage=os.environ["RAGGARD_TEST_RUNTIME"]
ws=["wsl.exe","-d","Ubuntu-24.04","-u","raggard","--exec"]
inventory=json.loads(Path("docs/phase0/execution/assets-49/models.cdx.json").read_bytes())
rows=inventory["components"]
for item in rows:
    name=item["name"]
    props={p["name"]:p["value"] for p in item["properties"]}
    [digest]=item["hashes"]
    if name=="@huggingface/tokenizers":
        h=digest["content"]
        path=base/"npm-cache/_cacache/content-v2/sha512"/h[:2]/h[2:4]/h[4:]
    elif props.get("raggard:license-source")=="model card only":
        path=base/"Raggard/models/potion-base-8M"/item["version"]/name
    else:
        path=runtime/name
    assert path.stat().st_size==int(props["raggard:bytes"])
    with path.open("rb") as f:
        state=hashlib.new(digest["alg"].replace("-","").lower())
        for block in iter(lambda:f.read(1048576),b""):
            state.update(block)
        assert state.hexdigest()==digest["content"]
    if name=="@huggingface/tokenizers":
        installed=Path("nexus/node_modules/@huggingface/tokenizers")
        with tarfile.open(path) as tgz:
            members={m.name.removeprefix("package/"):sha(tgz.extractfile(m).read()) for m in tgz if m.isfile()}
        assert members=={f.relative_to(installed).as_posix():sha(f.read_bytes()) for f in installed.rglob("*") if f.is_file()}
        assert members["LICENSE"]==props["raggard:notice-sha256"]
        print("tokenizers files",len(members))
    if name.endswith(".tar.gz"):
        folder="llama-"+item["version"]
        with tarfile.open(path) as tgz:
            members={m.name:sha(tgz.extractfile(m).read()) for m in tgz if m.isfile()}
            links={m.name:m.linkname for m in tgz if m.issym()}
        script="""import hashlib,json,sys,os
from pathlib import Path
os.chdir(sys.argv[2])
root=Path(sys.argv[1])
print(json.dumps([{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if not p.is_symlink() and p.is_file()},{str(p):os.readlink(p) for p in root.rglob('*') if p.is_symlink()}]))"""
        assert [members,links]==json.loads(run(*ws,"/usr/bin/python3.12","-I","-S","-B","-c",script,folder,stage))
        assert members[folder+"/LICENSE"]==props["raggard:notice-sha256"]==sha((runtime/"b13368.LICENSE").read_bytes())
        assert members[folder+"/llama-server"]==props["raggard:llama-server-sha256"]
        print("llama files, links",len(members),len(links))
    if name.endswith(".gguf"):
        assert run(*ws,"sha256sum",stage+"/model.gguf").decode().split()[0]==digest["content"]
        assert sha((runtime/"qwen.LICENSE").read_bytes())==props["raggard:notice-sha256"]
    if name.endswith(".deb"):
        entry="usr/share/doc/gcc-14-base/copyright" if name.startswith("gcc") else "usr/lib/x86_64-linux-gnu/libgomp.so.1.0.0"
        raw=run("tar.exe","-xOf",str(path),"data.tar.*")
        member=run("tar.exe","-xOf","-","./"+entry,data=raw)
        assert member==run(*ws,"cat",stage+"/lib/"+entry)
        key="notice" if name.startswith("gcc") else "libgomp.so.1.0.0"
        assert sha(member)==props["raggard:"+key+"-sha256"]
print("matched",len(rows),"components")
'@ | python -B -I -S -
~~~

## Validate the inventory format

This optional format check fetches the public SPDX enumeration over HTTPS. The repository already retains the CycloneDX schema. A changed SPDX snapshot requires independent review. The validator uses a local schema registry.

~~~powershell
@'
import hashlib, json, subprocess
from pathlib import Path
from jsonschema import Draft7Validator
from referencing import Registry, Resource
schema=Path("docs/phase0/execution/resume-05/sbom/bom-1.5.schema.json").read_bytes()
assert hashlib.sha256(schema).hexdigest()=="a00fcba23a44b72179ac1f288be4c3529b59f6e1b3719709a40685f177516b46"
spdx=subprocess.check_output(["curl.exe","-q","-fsSL","--max-time","12","https://cyclonedx.org/schema/spdx.schema.json"],timeout=15)
assert hashlib.sha256(spdx).hexdigest()=="33863a360fc4d348e183d89c1ca7aa0877f481e7eb55be2d4102a30386188a10"
registry=Registry().with_resource("http://cyclonedx.org/schema/spdx.schema.json",Resource.from_contents(json.loads(spdx)))
validator=Draft7Validator(json.loads(schema),registry=registry)
data=json.loads(Path("docs/phase0/execution/assets-49/models.cdx.json").read_bytes())
validator.validate(data)
data["components"][0]["type"]="invalid"
assert not validator.is_valid(data)
print("Valid BOM, rejected invalid type")
'@ | uv run --offline --no-project --with jsonschema==4.26.0 python -B -I -
~~~

For the Qwen notice, compare the public text with the cached digest recorded in the inventory.

~~~powershell
$uri=(Get-Content 'openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json' -Raw | ConvertFrom-Json).Qwen.licenseURL
python -I -B -S -c "import subprocess,hashlib; d=subprocess.check_output(['curl.exe','-q','-fsSL','--max-time','12', '$uri'],timeout=15);print(len(d),hashlib.sha256(d).hexdigest())"
Get-FileHash "$env:LOCALAPPDATA/Raggard/cw7/qwen.LICENSE" -Algorithm SHA256
~~~
