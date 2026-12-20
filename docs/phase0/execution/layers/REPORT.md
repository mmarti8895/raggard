# Static layer verification

RG-P0-ASSETS-49C, 20 December 2026. RG-P0-DEPS 7.6 contributes to 2.5 under CORE-009, CORE-011, CORE-012 and HUB-024. Base 9a455ff. The inputs are the [Compose pins](../../../../evaluation/dependencies/distribution/compose.json) and [registry responses](../distribution/registry/) reviewed for the [distribution candidate](../distribution/REPORT.md).

## Results

All 25 downloaded Linux amd64 layer descriptors matched their pinned byte counts and SHA-256 values. All 25 gzip streams produced the ordered uncompressed SHA-256 values in each image configuration. The [observations](observed.json) record layer sizes, hashes and the 13 Debian status files encountered. The LF-normalized observation has SHA-256 `716d90f1509324391b0228d4d3e80abc24a4e00f5e1f933e091655a5821987b8`.

| Service | Layers | Compressed bytes | Expanded bytes | Layers with dpkg status, one-based | Last observed installed records |
|---|---:|---:|---:|---|---:|
| nexus | 5 | 79,202,100 | 228,673,536 | 1, 3, 4 | 88 |
| contracts | 4 | 45,397,209 | 128,996,864 | 1, 2, 3 | 105 |
| postgres | 16 | 162,447,151 | 464,105,472 | 1, 3, 4, 5, 6, 9, 16 | 155 |
| Total | 25 | 287,046,460 | 821,775,872 | 13 snapshots | Counts overlap |

The last PostgreSQL snapshot lists postgresql-16 amd64 16.16-1.pgdg12+1. Each package entry gives its name, architecture and version separated by tabs. Count only records marked `install ok installed`. The observations describe individual status files. The reader never mounts a filesystem, applies overlay deletions, extracts files or executes image code. A package database cannot enumerate manually copied binaries, vendored code or compiled extensions.

## Reproduce

First review limited network access to the Docker Hub registry and its public download service. The [reader](../../../../evaluation/dependencies/layers/inventory.py) uses an anonymous pull grant in memory, strips it on redirect and emits no signed URL. Each request has a 35-second socket timeout, no retries and at most two redirects. Each compressed layer is bounded at 128 MiB and its expanded stream at 512 MiB. Second review kept the snapshots separate so replaced package versions remain distinguishable.

Use PowerShell 7 in the checkout root. The download needs public registry access. Keep the original record and compare a fresh run in memory.

~~~powershell
$d = 'evaluation/dependencies/layers'
$actual = python3.12.exe -B "$d/inventory.py"
if ($LASTEXITCODE) { throw 'Registry verification failed' }
$expected = Get-Content -LiteralPath docs/phase0/execution/layers/observed.json
if (($actual -join "`n") -cne ($expected -join "`n")) { throw 'Layer observations changed' }
~~~

The [offline tests](../../../../evaluation/dependencies/layers/test_inventory.py) first failed to import the missing reader. The final six tests passed, including a changed compressed digest, a mismatched expanded identity, size bounds, redirect handling, field selection and retained manifest correspondence. Independent lead review added explicit checks of all snapshot counts and expanded byte totals. Removing one package from the first contracts snapshot or adding one byte to its recorded size failed the corresponding assertion. Coverage recorded all 159 statements and 32 branches across the reader and its tests. Ruff lint, formatting, mypy and strict OpenSpec validation passed.

~~~powershell
$d = 'evaluation/dependencies/layers'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg-layers-49c.coverage"
$env:MYPYPATH=$d
python3.12.exe -B -m unittest discover -s $d
uvx --offline coverage==7.18.0 run --branch -m unittest discover -s $d
uvx --offline coverage==7.18.0 report -m --fail-under=100
uvx --offline ruff==0.17.7 check $d
uvx --offline ruff==0.17.7 format --check $d
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg-layer-types" --check-untyped-defs $d
openspec.cmd validate rg-p0-deps --strict
~~~

Keep 2.5 open. These checks establish byte correspondence to the recorded pins only. Publisher signatures, the complete filesystem and component inventory, source delivery, notices, license and advisory decisions and integration under an approved runtime remain outstanding. No distribution or execution approval follows.
