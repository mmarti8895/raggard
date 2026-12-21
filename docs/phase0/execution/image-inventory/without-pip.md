# Schema checker without pip

RG-P0-DEPS 2.5, December 21, 2026. CORE-009, CORE-011, CORE-012 and HUB-024. After 7.6 and [49E](members.md). Commits 1753de9, d629872 and 4fdb997. The [original image](python.md) stays on hold for [CVE-2024-47081](https://github.com/advisories/GHSA-9hjg-9r4m-mvj7). No image executed, no new trust decision and no replacement of the Compose pin.

## What changed

The private checker only uses the standard library. A synthetic startup module from PYTHONPATH ran during the old check. Changing isolated networking to host networking still produced staging output. [Staging](../distribution/REPORT.md) now checks the exact LF-normalized Compose configuration before writing. Python ignores environment overrides and skips site startup. A shadow package no longer interferes. Both schemas pass with the staged command on local CPython 3.12.10 and deliberate query schema drift returns exit 1.

Startup flags cannot remove a delivered dependency. Adding a cleanup layer would still ship the original pip wheel and the installed copy of Requests 2.32.3. The [offline builder](../../../../evaluation/dependencies/layers/without_pip.py) verifies the original manifest, configuration and layers before emitting a private [OCI layout](https://github.com/opencontainers/image-spec/blob/main/image-layout.md). It retains layers 1 and 2 and rewrites layers 3 and 4 as uncompressed TAR. No file is extracted to a host path. It drops the original history and publisher annotations and sets user 1000:1000. Use only a fresh directory under private storage.

The first test retained the synthetic forbidden payload. The revised test checks every layer, launcher links, digest and size, changed inputs and refusal to overwrite. Independent review compared all six blobs, all four expanded layer hashes and the full ledger. It prompted tests for both Python environment overrides and startup modules, a retained symlink and the complete staging receipt. The original inventory assertion failed at the old Compose digest before the receipt update.

Two builds produced manifest SHA-256 `08d113332a686507879142aad5974c450bc2cf783372cadf3bcf257ebe9e3caa`. The 553 omitted entries comprise 446 files (7,636,619 bytes), 106 directories and one symlink. They cover ensurepip, its bundled wheel, installed pip including Requests, pip metadata and launchers. All 6,092 retained entries match the original ledger, including 4,620 regular files and 6,016 visible entries of all types. The standard library retains tomllib/_types.py, identical to pip's vendored tomli counterpart. No general claim about duplicate bytes or other advisories follows.

## Replay from the 49E cache

Use the project root, PowerShell 7 and the frozen development environment. The index pin is specific to this offline build. Discard incomplete directories. Keep the inventory, notice and supplier reviews and an isolated runtime test as prerequisites for any selection. Do not import this layout into a daemon.

~~~powershell
$cache="$env:LOCALAPPDATA/Raggard/qualification/layers-49e"
$oci=Join-Path $env:TEMP ("rg-oci-"+[guid]::NewGuid().ToString("N"))
$oci
.venv/Scripts/python.exe -E -s -B evaluation/dependencies/layers/without_pip.py $cache $oci
if ($LASTEXITCODE) {throw "Layout failed"}
Get-Content "$oci/index.json"
Get-FileHash "$oci/index.json" | Select-Object -ExpandProperty Hash
$env:LAYOUT=$oci
@'
import gzip, json, os, sys
from pathlib import Path
from hashlib import sha256
sys.path.append(str(Path("evaluation/dependencies/layers").resolve()))
import members

root = Path(os.environ['LAYOUT'])
base = Path(os.environ["LOCALAPPDATA"]) / "Raggard/qualification/layers-49e"
data = (base/"contracts.json").read_bytes()
assert sha256(data).hexdigest() == '460035f34e7cae9d3b3a4e96d89ddfe1e14286a54795ce990aa3a98c66b4c08a'
index = (root/"index.json").read_bytes()
assert sha256(index).hexdigest() == 'e4d12307d16166c50e56af5ef3a5c99e5994cc93a5c543c93b22478a82445d61'
referenced = set()
def blob(item):
    name = item['digest'].removeprefix('sha256:')
    referenced.add(name)
    raw = (root/'blobs/sha256'/name).read_bytes()
    assert len(raw)==item['size'] and sha256(raw).hexdigest()==name
    return raw
manifest = json.loads(blob(json.loads(index)['manifests'][0]))
config = json.loads(blob(manifest['config']))
assert config['config']['User']=='1000:1000'
history, visible = [], {}
for i,(item,diff) in enumerate(zip(manifest['layers'],config['rootfs']['diff_ids'],strict=True),1):
    raw = blob(item)
    if i < 3:
        assert raw == (base/f'contracts-{i}.tgz').read_bytes()
        raw = gzip.decompress(raw)
    assert 'sha256:'+sha256(raw).hexdigest()==diff
    members.apply(raw,i,history,visible)
assert referenced == {f.name for f in (root/'blobs/sha256').iterdir()}
for item in history:
    item["current"] = visible.get(item["path"]) is item
def omit(item):
    parts=item["path"].split("/")
    return bool({"ensurepip","pip","pip3","pip3.12","pip-25.0.1.dist-info"}.intersection(parts))
assert history == [item for item in json.loads(data) if not omit(item)]
assert len(history)==6092 and len(visible)==6016
ledger=json.dumps(history,sort_keys=True,separators=(",",":")).encode()
print(sha256(ledger).hexdigest(),len(history),len(visible))
assert sha256(ledger).hexdigest()=='7e464271a441c45dae8486b1385bffcd1ae433caa7cc4a073d1e8d99fd048d26'
'@ | .venv/Scripts/python.exe -I -B -S -
if ($LASTEXITCODE) { throw "Layout verification failed" }
~~~
