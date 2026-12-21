# Compose package versions and build inputs

RG-P0-ASSETS-49D, 20 December 2026, base d503976. Partial evidence for [RG-P0-DEPS 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md) under CORE-009, CORE-011, CORE-012 and HUB-024. The [staged candidate](../distribution/REPORT.md) and [layer observations](../layers/REPORT.md) supply the inputs from 7.1 and 7.6. No image downloads or execution.

## Subsequent byte checks

The [49E file inventory](members.md) records all delivered entries and the subset visible after replacements and removals. It includes the entrypoint check for 49D.4. Review the [Python and pip comparison](python.md), [Node release](node.md), [Yarn and gosu](tools.md), [PostgreSQL parent](postgres.md) and [pgvector sources](pgvector.md) against the seven original questions below. Do not infer publisher authentication from matching layers. Retain the Requests advisory and outstanding build, notice and delivery review.

## Package review scope

[packages.tsv](packages.tsv) contains 206 distinct package, architecture and version combinations across 159 package and architecture pairs. Of those pairs, 27 have two versions and 10 have three. For example, `libc6` is `2.36-9+deb12u10` in contracts, `2.36-9+deb12u13` in nexus and `2.36-9+deb12u14` in postgres. Keep these builds separate for source, notice and advisory review. Matching version strings alone cannot establish identical archive bytes.

Each service column gives the first one-based layer whose Debian status snapshot lists that exact combination as installed. A dash means no observation. All subsequent snapshots for that service retain the row. Expanding the index reproduces all 1,394 entries in the 13 [snapshots](../layers/observed.json). A first observation may follow installation. The snapshots omit intermediate build packages and cannot establish filesystem contents after deletions.

The postgres layer 9 snapshot lists `libpq5` 18.7-1.pgdg12+2 and `libllvm19` 1:19.1.7-3~deb12u1 alongside server 16.16-1.pgdg12+1. Check these exact Debian builds separately from the Ubuntu lab. Both contracts and postgres list `libsqlite3-0` with different revisions. [ADR 0009](../../../adr/0009-postgresql-only.md) excludes the application storage adapter. These rows establish no application use or license clearance.

## Inputs outside package records

The table maps nonempty configuration history entries to manifest layers in order. These are build declarations. The records contain no file inventory or verified signature for these components. Use each row as a separate open follow-up under 2.5.

| ID | Service and layer | Retained claim | Evidence needed |
|---|---|---|---|
| 49D.1 | [contracts](../distribution/registry/py.config.json) 3 and 4 | CPython 3.12.10 built with ensurepip and loadable SQLite extensions. Layer 4 creates aliases. The declared source archive SHA-256 is `07ab697474595e06f06647417d3c7fa97ded07afc1a7e4454c5639919b46eaea`. | Verify the signed source, compiled modules, pip version and bundled dependencies. |
| 49D.2 | [nexus](../distribution/registry/node.config.json) 3 | The amd64 recipe selects `node-v24.14.0-linux-x64.tar.xz` and invokes npm. | Match the signed Linux release, npm and vendored libraries. [Windows evidence](../assets-49b/REPORT.md) covers a different binary. |
| 49D.3 | nexus 4 | The recipe extracts `yarn-v1.22.22.tar.gz` under `/opt`. | Verify the release signature and inventory bundled modules. |
| 49D.4 | nexus 5 | Copies `docker-entrypoint.sh`. | Match script bytes to the annotated Node recipe revision. |
| 49D.5 | [postgres](../distribution/registry/pg.config.json) 4 | The amd64 recipe downloads gosu 1.19 as `/usr/local/bin/gosu`. | Match the signed binary and identify compiled dependencies. |
| 49D.6 | postgres 8, 10, 13 and 14 | Adds the PGDG keyring, changes the sample configuration, copies two entrypoint scripts and links a third name. | Identify the parent build, verify the key and account for modified and copied files. |
| 49D.7 | postgres 15 and 16 | Adds pgvector Git tag v0.8.7, then builds and installs it, copies LICENSE and README.md and removes the source directory. | Verify the source commit and bytes in layer 15 even if hidden after layer 16. Match installed extension, SQL files and notices separately. |

The [Python manifest](../distribution/registry/py.json) names Dockerfile source revision `90aa427282f3f8283652c97011a511a77ea699b8`. The [Node manifest](../distribution/registry/node.json) names `62ab97e3a124eeaa6e12aa36815f5d71d498ce29`. Their `org.opencontainers.image.base.digest` values differ despite the shared `debian:bookworm-slim` label. The [postgres manifest](../distribution/registry/pg.json) supplies neither a source revision nor a base digest. These annotations cannot authenticate a publisher.

Keep 2.5 open. Resolve each input against the exact layer bytes and final filesystem, including deleted files in distributed layers. Complete publisher, source delivery, SBOM, license, notice and advisory checks before acceptance. Runtime integration remains separate.

## Offline replay

Run from the repository root in PowerShell. The initial check failed on the missing index. Python 3.12.10 then matched the [Compose pins](../../../../evaluation/dependencies/distribution/compose.json), config digests, 25 ordered descriptors and diff IDs, and every snapshot. Changing adduser 3.134 to 3.135 in memory caused the expected assertion failure. All 14 local links and strict OpenSpec validation passed. The final Python output line reports 206 combinations, 159 pairs and the version counts. The LF-normalized TSV SHA-256 is `68d9bca457021cd8f43ea7d6fc6d71105c33fdb791baf3a735af7dc7a123ed94`.

~~~powershell
@'
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json

root = Path("docs/phase0/execution")
compose = json.loads(Path("evaluation/dependencies/distribution/compose.json").read_bytes())
raw = (root / "layers/observed.json").read_bytes().replace(b"\r\n", b"\n")
assert sha256(raw).hexdigest() == "716d90f1509324391b0228d4d3e80abc24a4e00f5e1f933e091655a5821987b8"
observed = json.loads(raw)
images = {"contracts": "py", "nexus": "node", "postgres": "pg"}
assert images.keys() == observed.keys() == compose["services"].keys()
seen = defaultdict(dict)
for service, stem in images.items():
    registry = root / "distribution/registry"
    manifest = (registry / f"{stem}.json").read_bytes()
    config = (registry / f"{stem}.config.json").read_bytes()
    pin = compose["services"][service]["image"]
    assert observed[service]["image"] == pin
    assert pin.endswith("@sha256:" + sha256(manifest).hexdigest())
    m, c = json.loads(manifest), json.loads(config)
    assert m["config"]["digest"] == "sha256:" + sha256(config).hexdigest()
    history = [h for h in c["history"] if not h.get("empty_layer")]
    layers = observed[service]["layers"]
    rows = zip(layers, m["layers"], c["rootfs"]["diff_ids"], history, strict=True)
    for i, (layer, desc, diff, step) in enumerate(rows, 1):
        assert layer["digest"] == desc["digest"] and layer["diff_id"] == diff
        assert layer["bytes"] == desc["size"]
        if layer.get("packages") is not None:
            for key in layer["packages"]:
                seen[key].setdefault(service, str(i))
            assert sorted(k for k in seen if service in seen[k]) == sorted(layer["packages"])
        print(service, i, desc["digest"], repr(step["created_by"][:48]))
lines = ["\t".join(["package", "arch", "version", *images])]
for key, first in sorted(seen.items()):
    lines.append("\t".join([key, *(first.get(s, "-") for s in images)]))
index = root / "image-inventory/packages.tsv"
assert index.read_text(encoding="utf-8") == "\n".join(lines) + "\n"
counts = Counter(k.rsplit("\t", 1)[0] for k in seen)
print(len(seen), len(counts), Counter(counts.values()))
'@ | python3.12.exe -I -B -
if ($LASTEXITCODE) { throw 'Image inventory mismatch' }
openspec.cmd validate rg-p0-deps --strict
~~~
