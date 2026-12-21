# Delivered files in the three Compose candidates

RG-P0-ASSETS-49E, December 20, 2026. Partial 2.5 under CORE-009, CORE-011, CORE-012 and HUB-024, after 7.6 and [49D](REPORT.md). Check every delivered TAR entry and retain files later removed or replaced. No mounts, unpacking, execution or production approval.

| Service | All entries | Last visible | Regular files delivered | Visible regular files | Notice candidates |
|---|---:|---:|---:|---:|---:|
| contracts | 6,645 | 6,569 | 5,066 | 5,039 | 105 |
| nexus | 7,131 | 7,054 | 5,616 | 5,579 | 249 |
| postgres | 11,663 | 11,026 | 8,929 | 8,619 | 154 |

The [reader](../../../../evaluation/dependencies/layers/members.py) records layer, path, mode, owner, group, type, link target, size and regular file SHA-256. It also reads 203 Node package manifests. The notice column is a filename search and may miss embedded notices. The full JSON ledgers remain in the private qualification cache. Rebuild them with the commands below. Each digest covers the whole ordered history and the current flag for each entry.

The visible view covers the exact three images only. Each path takes its latest entry after applying simple lower-layer removal markers before additions. PostgreSQL removes one pager link, one apt lists directory and 170 pgvector entries. [pgvector source comparison](pgvector.md) includes those hidden files. No link traversal, opaque directory or general filesystem emulation. Independent Codex review streamed all 25 layers, confirmed all three ledgers field by field, and found no non-directory parents or dangling hard links in this view.

For 49D.4 the [Node entrypoint at the declared revision](https://raw.githubusercontent.com/nodejs/docker-node/62ab97e3a124eeaa6e12aa36815f5d71d498ce29/24/bookworm-slim/docker-entrypoint.sh) and layer 5 usr/local/bin/docker-entrypoint.sh both hashed to `a15ac9589c04baf9da95b08e0e79b5cf1d75ab8dc64e06a5e68e4ceb0ad7c8ea`. Downloaded as text with curl --fail --max-time 15 --max-filesize 65536 and checked with Get-FileHash. For 49D.6 the postgres ledger identifies the scripts and keys by digest. Publisher and parent build authentication, embedded components, per-file obligations, actual delivery and security disposition remain open.

## Acquire missing archives only

Use the reviewed [anonymous reader](../layers/REPORT.md) and pinned inputs. No user credentials. Run from the project root with PowerShell and Python 3.12.10, without optimization. The private cache holds compressed layers only as inert bytes. Skip acquisition if all 25 are present.

~~~powershell
$env:RG_QUALIFICATION="$env:LOCALAPPDATA/Raggard/qualification"
@'
import json,os
from pathlib import Path
from urllib.request import Request
from evaluation.dependencies.layers import inventory as inv
cache = Path(os.environ["RG_QUALIFICATION"]) / "layers-49e"
cache.mkdir(exist_ok=True)
for service, info in json.loads(Path("docs/phase0/execution/layers/observed.json").read_bytes()).items():
    repo, pin = info["image"].removeprefix("docker.io/").split("@")
    assert repo in ("library/node", "library/python", "pgvector/pgvector")
    assert json.loads(inv.COMPOSE.read_bytes())["services"][service]["image"] == info["image"]
    grant = Request(f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull")
    token = json.loads(inv.get(grant, 32768))["token"]
    for i,layer in enumerate(info["layers"],1):
        amount, digest = layer["bytes"], layer["digest"]
        assert 0 < amount <= inv.MAX_BLOB
        dest = cache / f"{service}-{i}.tgz"
        if dest.exists():
            blob = dest.read_bytes()
        else:
            req = Request(f"https://registry-1.docker.io/v2/{repo}/blobs/{digest}")
            req.add_unredirected_header("Authorization", "Bearer " + token)
            blob = inv.get(req, amount)
        if inv.digest(blob) != digest or len(blob) != amount:
            raise ValueError("Changed archive")
        if not dest.exists():
            with dest.open("xb") as output:
                output.write(blob)
    print(service, len(info["layers"]))
'@ | .venv/Scripts/python.exe -B -
if ($LASTEXITCODE) { throw 'Layer acquisition failed' }
~~~

## Offline replay

~~~powershell
$env:RG_QUALIFICATION="$env:LOCALAPPDATA/Raggard/qualification"
$env:PYTHONPATH="$PWD/evaluation/dependencies/layers"
@'
import inventory as inv, members
import json, os, re
from collections import Counter
from pathlib import Path
cache = Path(os.environ["RG_QUALIFICATION"]) / "layers-49e"
folder = Path("docs/phase0/execution")
observed = (folder/"layers/observed.json").read_bytes().replace(b"\r\n", b"\n")
assert inv.digest(observed) == "sha256:716d90f1509324391b0228d4d3e80abc24a4e00f5e1f933e091655a5821987b8"
summary = {}
for service, info in json.loads(observed).items():
    history, visible = [], {}
    for i, row in enumerate(info["layers"],1):
        desc = {"size":row["bytes"], "digest":row["digest"], "mediaType":inv.MEDIA}
        with (cache/f"{service}-{i}.tgz").open("rb") as source:
            blob = source.read(desc["size"]+1)
        members.apply(inv.verified_tar(desc, row["diff_id"], blob), i, history, visible)
    for item in history:
        item["current"] = visible.get(item["path"]) is item
    data = json.dumps(history, sort_keys=True, separators=(",",":")).encode()
    ledger = cache/f"{service}.json"
    if ledger.exists():
        assert data == ledger.read_bytes()
    else:
        with ledger.open("xb") as target:
            target.write(data)
    summary[service] = {
        "history": Counter(x["kind"] for x in history),
        "visible": Counter(x["kind"] for x in visible.values()),
        "sha256": inv.digest(data),
        "whiteouts":[x["path"] for x in history if x["kind"]=="whiteout"],
        "notice_candidates":sum(1 for x in history if x["kind"]=="file" and re.search(r"(?i)^(licen[cs]e|copyright|notice|copying)(?:[.-]|$)", Path(x["path"]).name)),
        "modules":sum("module" in x for x in history)
    }
assert [v["sha256"] for v in summary.values()] == [
    "sha256:460035f34e7cae9d3b3a4e96d89ddfe1e14286a54795ce990aa3a98c66b4c08a",
    "sha256:f3812e1ce9ae6d884c74455c3655b84de585e71fb51f13d7935fbb726c24b2cf",
    "sha256:8d3272411ad5a9e85023c9111070e5dd6c5e8c4c40f6899844707e641fd59b60"]
print(json.dumps(summary, sort_keys=True, indent=2))
'@ | .venv/Scripts/python.exe -B -
if ($LASTEXITCODE) { throw 'Member inventory mismatch' }
~~~

## Verification

Tests first failed for the missing reader and missing module identity. The first scan rejected a root directory entry. A regression now accepts the directory metadata while rejecting a regular file at the root. Tests also cover duplicate and malformed paths, unsupported opaque markers, same-layer additions, hidden siblings and changed payloads. Ten tests passed with 242 statements and 54 branches fully covered. Ruff checks and mypy passed.

~~~powershell
$d = 'evaluation/dependencies/layers'
$env:COVERAGE_FILE="$env:TEMP/rg-members.coverage"
$py='.venv/Scripts/python.exe'
& $py -m ruff check $d
& $py -m ruff format --check $d
& $py -m mypy --no-explicit-package-bases --check-untyped-defs $d
& $py -B -m coverage run --branch -m unittest discover -s $d
& $py -m coverage report -m --fail-under=100
~~~
