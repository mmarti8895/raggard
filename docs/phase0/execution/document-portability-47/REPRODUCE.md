# Run the document comparison in PowerShell 7

Use the [Portability-45 prerequisites](../postgres-portability-45/REPRODUCE.md) and verified inputs. The hash below binds the setup through the identity check. The document child uses only the namespace input verifier. It neither starts PostgreSQL nor executes the generated checkpoint script. Compare the final JSON to the saved observation. Keep the original signed archive and isolation requirements.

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
previous=checked(native.parents[1]/'postgres-portability-45/observations.json','2ed38d77a3558e75947ccac4517c2472249eca83479e843992644896de47d81e')
child=identity+module.decode()+r'''
import importlib.metadata, resource, runpy, sys
from pathlib import Path
for which,bound in [(resource.RLIMIT_FSIZE,268435456),(resource.RLIMIT_CPU,30),
                    (resource.RLIMIT_AS,1073741824),(resource.RLIMIT_NOFILE,256),
                    (resource.RLIMIT_NPROC,64),(resource.RLIMIT_CORE,0)]:
    resource.setrlimit(which,(bound,bound))
profile=runpy.run_path("evaluation/dependencies/postgres_controls/namespace.py")
run=profile["RunPaths"].from_path(Path("/tmp/raggard-resume-02/pgdg16-namespace-doc47"))
verified,_=profile["verify_namespace"](run)
guard=profile["BootstrapGuard"]()
sys.addaudithook(guard)
guard.check()
sys.path.append(str(verified.site))
import orjson,jsonpatch,jsonpointer
versions={m.__name__:importlib.metadata.version(m.__name__) for m in (orjson,jsonpatch,jsonpointer)}
assert versions=={"jsonpatch":"1.48","jsonpointer":"3.12","orjson":"3.13.0"}
for m in (orjson,jsonpatch,jsonpointer):
    assert Path(m.__file__).resolve().is_relative_to(verified.site)
patch=jsonpatch.JsonPatch([
    {"op":"replace","path":"/a~1b~0c/0","value":"checked"},
    {"op":"add","path":"/a~1b~0c/-","value":"current"}])
rows=[]
for row in json.load(sys.stdin):
    state=row['record']['state']['evidence']
    doc=dict(owner=row['record']['scope'][0],source=state['source'],revision=state['revision'],
             span=state['bytes'],text="Release\nCaf\u00e9 opens now.\n",notes={"a/b~c":["draft"]})
    raw=orjson.dumps(doc,option=orjson.OPT_SORT_KEYS)
    new=revise_notes(doc,patch.apply)
    assert jsonpointer.resolve_pointer(new,"/notes/a~1b~0c/1")=="current"
    try:
        revise_notes(doc,jsonpatch.JsonPatch([{"op":"add","path":"/owner","value":"foreign"}]).apply)
    except ValueError as error:
        assert str(error)=="Only notes can change"
    else:
        raise AssertionError("Protected field accepted")
    assert orjson.dumps(doc,option=orjson.OPT_SORT_KEYS)==raw
    rows.append(orjson.dumps(new,option=orjson.OPT_SORT_KEYS).hex())
guard.check()
print(json.dumps(dict(versions=versions,records=rows)))
'''
out=subprocess.run(cmd+['-c',child],input=json.dumps(previous['records']).encode(),
                   cwd=lab,capture_output=True,timeout=45)
assert out.returncode==0,out.stderr[-350:]
print(out.stdout.decode().strip())
'@
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
