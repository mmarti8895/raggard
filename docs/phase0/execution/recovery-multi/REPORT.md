# Two outstanding reads in one portable checkpoint

RG-P0-DEPS 4.2, offline recovery experiment. CORE-009, CORE-011, CORE-012 and HUB-024. Based on d503976 after 1.1 and the isolated preparation in 7.3. [ADR 0015](../../../adr/0015-phase-zero-qualification.md) and the [execution register](../parallel-tracks.md#qualification-boundary) retain the PostgreSQL handoff requirement. Keep 4.2 open.

## Scope and checks

The [test](../../../../evaluation/dependencies/recovery/test_multi.py) starts from both retained [Portability-45 records](../postgres-portability-45/observations.json). It adds two synthetic pending read entries to each checkpoint tuple and passes them through the [existing exporter and independent JSON reader](../../../../evaluation/dependencies/postgres_controls/portability_cases.py). The [accounting check](../../../../evaluation/dependencies/recovery/multi.py) computes a balance from that snapshot and a supplied receipt history. It issues no action, approval or publication.

The first design review kept the original review, scope, evidence, channel versions and seven unidentified reserved units intact. The second required each receipt to match the current full checkpoint digest, dispatch ID and fence. A changed write under the same checkpoint ID invalidates the old digest. Matching duplicate receipts count once. Conflicts abort the calculation and leave the source unchanged.

## Results

Two imports per owner produced one 382-byte record per owner, 77 bytes above each 305-byte source. Each additional read reserves five or four units. Alpha's matching receipts report three and one units used.

| Owner and observed receipts | Spent | Reserved | Available | Pending reads |
|---|---:|---:|---:|---|
| Alpha, none | 21 | 16 | 63 | left and right |
| Bravo, none | 42 | 16 | 42 | left and right |
| Alpha, left twice | 24 | 11 | 65 | right |
| Alpha, right | 22 | 12 | 66 | left |
| Alpha, both in either order with retries | 25 | 7 | 68 | none |

A preliminary calculation using only the inherited budget returned 72 available for Alpha when the test expected 63. Counting each outstanding reservation before settlement fixed this. Additional negative cases exposed unhandled malformed dispatches and accepted duplicate JSON keys. The replay now rejects malformed writes, duplicate keys, unsupported evidence revisions, overcommitment, revoked grants, stale fences, foreign or conflicting receipts and out-of-range charges. Reversing the write order requires new receipts bound to the new digest.

## Reproduction

Use PowerShell 7 from the checkout root with the existing development environment and local OpenSpec CLI.

~~~powershell
$py = ".venv/Scripts/python.exe"
$dir = "evaluation/dependencies/recovery"
$files = @("$dir/multi.py", "$dir/test_multi.py")
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:OPENSPEC_TELEMETRY = "0"
& $py -m ruff check @files
& $py -m ruff format --check @files
& $py -m mypy @files
& $py -m coverage run --branch -m unittest discover -s evaluation/dependencies/recovery
& $py -m coverage report --fail-under=100 -m @files
& $py -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
openspec.cmd validate rg-p0-deps --strict
~~~

Windows, Python 3.12.10, Ruff 0.17.7, mypy 1.18.2 and coverage.py 7.18.0. Twelve recovery tests passed, including eight new cases. The two new files covered all 153 statements and 40 branches. Eleven handoff, cutover and switch regressions passed. Lint, format, type and strict OpenSpec checks passed.

| Input | SHA-256 over UTF-8 with LF |
|---|---|
| multi.py | b30308cdffd27b168511cddb0f3537dbc1749b4475a70790183639bb90034040 |
| test_multi.py | 92add37715ea6f509ba7c44cbd185e6b6ddc0316510bd2c515acd3e195526b79 |
| portability_cases.py | 93c234b57e238b65517f95ce81e2de468a31771807722fd72d4cffe75ffad3c4 |

## Migration limits

Every replay decodes and verifies the full checkpoint and scans the supplied history. The fixture trusts the grant map and complete receipt history. It has no persistent protection against omitting a previously observed receipt. It models two simultaneously outstanding reads without concurrent processes. The original [live recovery](../recovery/REPORT.md) still allows one dispatch per owner. A durable target needs separate dispatch identities, transactional settlement, live policy checks and crash and contention tests under the qualified PostgreSQL profile. No new database, framework or provider ran here. No production, runtime comparison or dependency acceptance follows.
