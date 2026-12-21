# Phase 0 verification matrix

21 December 2026 · Base `8020d3a` · [Decision register and owners](PRODUCTION_READINESS.md) · [Security review](SECURITY_REMEDIATION.md). IDs below refer to [the active tasks](execution/qualification-followup.md). Commits identify tested changes. The linked procedures contain the exact inputs and digests. An unchanged historical result retains its original environment and review limits.

| Task and change | Verification and expectation | Observed | Review and limit |
|---|---|---|---|
| 2.4 · c77a0fb, 235aeee | [Native-40 offline replay](execution/native-40/REPORT.md#offline-replay), Windows CPython 3.12.10. Compare both archive pairs without accepting unrelated differences. | 6 passed. 212 statements, 36 branches, 100%. Matching normalized representations. All 1,130 retained vendored files matched. | Lead replay and independent engineering review confirmed scope. Require actual build records and binary disposition. |
| 2.5 · 6c341d1 | [Contained schema run](execution/image-inventory/runtime.md#historical-isolated-schema-experiment), Ubuntu WSL. Reject writes, IPv4 stream socket creation and schema drift. | One real private run after launcher fix. Exit 0 then 1 as expected. 105 statements, 20 branches, 100%. | Independent review closed the direct-invocation finding. Keep this image on hold. |
| 2.5 · 24dd39e | [Build-only staging and live health](execution/image-inventory/runtime.md), Windows and WSL. Omit checker, preserve both remaining configurations. | 10 tests per OS. Windows 229 statements, 50 branches, 100%. Equal inventories. Local Node served 11/11 assets and denied 4/4 private paths. | Independent review confirmed lock drift fix. Docker and full application packaging pending. |
| 3.1 · d407014, c572aed | [Exclusion guard](execution/cache-exclusion/REPORT.md#reproduce), Windows and WSL. Detect direct dependencies and selected dispatch paths. | 6 passed per OS. 81 statements and 36 branches, 100% on Windows. | Engineering and security reviewers limit this to the static property. Do not retry rejected work. |
| 3.4 · 065be65 | [MCP 2.3.0](execution/mcp-sessions/stream.md), pinned isolated Ubuntu child. Require a current grant after progress. | 7 closure checks and 5 isolated tests passed. 1 allowed, 6 denied streams. 101 new statements, 10 branches, 100%. All fixtures 293/30 at 100%. | Lead review caught retained principal map. Denial verified after fix. Durable audit and final network handoff still pending. |
| 4.2 · 367aa4d, dbfcba6, ec0781b | [Real PostgreSQL join](execution/recovery-multi/JOINS.md), isolated Ubuntu lab. Compare committed receipts, balances, evidence, rollback and restored access. | Two runs after writer fix, six races each. 26 recovery and 11 adjacent tests passed. Replay 67 statements, 4 branches, 100%. | Engineering review identified checkpoint concurrency. Security review confirmed lock order. SQL exercised live without line coverage. The final privilege checks denied 42 direct metadata reads and 7 source inserts across seven states. |
| Foundation 1.3 · c572aed | [Foundation CI](../../.github/workflows/foundation.yml), Python 3.12.10, uv 0.11.2. Require a wheel actually installed under the venv prefix, functional CLI and matching bytes. | 102 passed and 41 subtests passed on each OS from source and again from the wheel. Source coverage per OS 715 statements, 132 branches, 100%. | Independent CI review passed locally. No hosted result or production approval. |

## Clean build replay

Use a disposable checkout at the reviewed commit. Run the [static guard](execution/cache-exclusion/REPORT.md#integrated-check) in that checkout. Use the matching reviewed tool and interpreter caches. The command below creates a separate Windows build directory. The Linux run used the same LF-normalized files and permissions, with the Linux cache, verified uv wheel and extracted binary. No installation into a shared environment. Use existing verified assets only.

~~~powershell
$ErrorActionPreference='Stop';$PSNativeCommandUseErrorActionPreference=$true
$stage=Join-Path $env:TEMP ("rg-v1-"+[guid]::NewGuid())
@'
from pathlib import Path
import sys
for name in 'src tests/components tests/contracts docs/contracts pyproject.toml uv.lock PRD.md docs/requirements/resource-integration/PRD.md eval/manifests/development.json docs/phase0/platform-results/development.json'.split():
    p = Path(name)
    for f in ([p] if p.is_file() else p.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts:
            dst = Path(sys.argv[1])/f
            dst.parent.mkdir(exist_ok=True,parents=True)
            dst.write_bytes(f.read_bytes().replace(b'\r\n', b'\n'))
            dst.chmod(0o644)
'@ | .venv/Scripts/python.exe -I -S -B - "$stage"
Set-Location -LiteralPath $stage; $stage
$env:UV_OFFLINE='1'; $env:UV_PYTHON='3.12.10'; $env:UV_NO_PROGRESS='1'
uv lock --check
uv sync --frozen --extra qualification --python 3.12.10
uv run --no-sync ruff check src tests/components tests/contracts
uv run --no-sync ruff format --check src tests/components tests/contracts
uv run --no-sync mypy src tests/components tests/contracts
uv run --no-sync python -m raggard.contracts.export --check
uv run --no-sync coverage run --branch --source=raggard -m pytest -q
uv run --no-sync coverage report -m --fail-under=100
uv pip check
uv build --offline --no-cache --wheel --out-dir wheels
$wheel=(Get-Item wheels/*.whl).FullName
Get-FileHash pyproject.toml,uv.lock,.venv/Scripts/python.exe,(Get-Command uv).Source,$wheel | Select-Object -ExpandProperty Hash
uv pip install --offline --no-deps --reinstall $wheel
@'
import sys
from pathlib import Path
import raggard.v1.cli as cli
assert Path(cli.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), cli.__file__
print("Installed wheel CLI verified")
'@ | .venv/Scripts/python.exe -I -B -
.venv/Scripts/python.exe -I -B -m pytest -q
uv pip check
'{"query":"x","source_ids":["repo-1"],"budget":{"max_tool_calls":4}}' | .venv/Scripts/raggard-contract.exe query
$PSNativeCommandUseErrorActionPreference=$false
'{"query":"x","source_ids":["repo-1"],"budget":{"max_tool_calls":31}}' | .venv/Scripts/raggard-contract.exe query
if ($LASTEXITCODE -ne 2) { throw "Expected budget rejection" }
~~~

The last command deliberately exits 2. The actual Windows checks used the full launcher path with `$LASTEXITCODE`. Both operating systems returned operation metadata for the first request and only `Invalid request` for the second.

Run the following under the unprivileged Ubuntu 24.04 WSL account, with `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR` and `TOOLS` pointing to the existing private Linux cache, managed interpreters and verified uv input directory. The script runs the frozen job body verbatim. The hosted tool installation and Actions checkout were not run.

~~~bash
set -euo pipefail
stage=$(mktemp -d /tmp/rg-v1.XXXXXXXX)
export HOME=$stage RUNNER_TEMP=$stage UV_OFFLINE=1 UV_CACHE_DIR="${UV_CACHE_DIR:?}" UV_PYTHON_INSTALL_DIR="${UV_PYTHON_INSTALL_DIR:?}" UV_PYTHON=3.12.10 UV_NO_PROGRESS=1
prev="${TOOLS:?}"
export PATH="$prev/bin:/usr/bin:/bin"
echo "be4bb136bbc8840ede58663e8ba5a9bbf3b5376f7f933f915df28d4078bb9095  $prev/uv.whl" | sha256sum -c -
echo "5c339318bf969cb34848d7616a0c9e6ab27478a8b5cb46dd3ae94d182ea5aa8d  $prev/bin/uv" | sha256sum -c -
python3 -I -B -S - "$stage" <<'PY'
from pathlib import Path
import sys
for name in 'src tests/components tests/contracts docs/contracts pyproject.toml uv.lock PRD.md docs/requirements/resource-integration/PRD.md eval/manifests/development.json docs/phase0/platform-results/development.json'.split():
    p = Path(name)
    for f in ([p] if p.is_file() else p.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts:
            dst = Path(sys.argv[1])/f
            dst.parent.mkdir(exist_ok=True,parents=True)
            dst.write_bytes(f.read_bytes().replace(b'\r\n', b'\n'))
            dst.chmod(0o644)
PY
sed -n '/^          uv lock --check/,$p' .github/workflows/foundation.yml | tr -d '\r' | cut -c11- > "$stage/replay.sh"
cd "$stage"
echo "$PWD"
bash -euo pipefail replay.sh
printf '%s' '{"query":"x","source_ids":["repo-1"],"budget":{"max_tool_calls":4}}' | .venv/bin/raggard-contract query
printf '%s' '{"query":"x","source_ids":["repo-1"],"budget":{"max_tool_calls":31}}' | .venv/bin/raggard-contract query && exit 1 || test "$?" = 2
~~~

The first assertion in an editable workspace resolved the source checkout. The new job replaces the editable distribution with its wheel in the disposable environment and rejects that source path. A malformed heredoc initially failed on Linux. The corrected job passed. Both clean builds produced SHA-256 `3e732fa89f53700f01ef6af865dfa5a6a51a8a52bbd9b9b196a572b4edb1cad9`. Lock, project, launcher, interpreter and uv hashes match the input rows of the [local build table](../../openspec/changes/rg-p0-foundation/qualification.md#reviewed-local-build-and-immutability). Its historical wheel predates issuer and budget changes. Windows verified 26 installed packages and Linux 25. Lock resolution, frozen sync, Ruff lint and format, mypy, schema drift, coverage, compatibility checks and offline wheel builds passed. The Windows launcher digest alone cannot prove the base interpreter distribution.

The Windows Store execution alias could not be hashed directly. Resolving the files through the running build interpreter's base prefix gave supplementary local identities. Full toolchain review remains open.

~~~powershell
@'
import sys,pathlib,hashlib
for name in ("python.exe","python312.dll","python3.dll"):
    print(name, hashlib.sha256((pathlib.Path(sys.base_prefix)/name).read_bytes()).hexdigest())
'@ | .venv/Scripts/python.exe -I -B -
~~~

| Windows base input | Observed SHA-256 |
|---|---|
| python.exe | `5365b422ee178f691988eb937b7abca5f48910b148f76fcce6dbaf5585c948d0` |
| python312.dll | `9a0e3435aaa680d868150f87ab3e388ad2eebc22f87e036155c7b4eda8cd2120` |
| python3.dll | `fb975a606e7fbf74f64260e3f60c3490b4f74a183c0926fd6ed1ac4c52ac7b1c` |

## Integrated regressions

Run from repository root in PowerShell 7 with the reviewed development environment, OpenSpec on PATH and the private inputs described above. The [MCP](execution/mcp-sessions/stream.md), [database](execution/recovery-multi/JOINS.md) and [image](execution/image-inventory/runtime.md) guides document their separate boundaries. No approved production service or UI behavior changed. Reuse [nine local journeys and their screenshots](../../openspec/changes/archive/2026-12-20-rg-p0-local/ranking.md) only for the unchanged browser profile. No new browser demo or production comparison.

~~~powershell
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
$env:OPENSPEC_TELEMETRY='0'
$py = '.venv/Scripts/python.exe'
$env:RG_QUALIFICATION = Join-Path $env:LOCALAPPDATA 'Raggard/qualification'
$env:COVERAGE_FILE=Join-Path $env:TEMP ("rg-native40-"+[Guid]::NewGuid()+".coverage")
$dir='evaluation/dependencies/native40'
& $py -B -m ruff check $dir
& $py -B -m ruff format --check $dir
& $py -B -m mypy --follow-imports=silent $dir
& $py -B -m coverage run --branch -m unittest discover -s $dir -p 'verify_*.py'
& $py -B -m coverage report --include='*verify_artifacts.py,*verify_sources.py' --fail-under=100 -m
$env:MYPYPATH="."
$env:COVERAGE_FILE=Join-Path $env:TEMP ("rg-join-"+[Guid]::NewGuid()+".coverage")
$d="evaluation/dependencies/recovery"
$test="$d/test_joins.py"
& $py -B -m coverage run --branch -m unittest discover -s $d
& $py -B -m coverage report --include='*test_joins.py' --fail-under=100 -m
& $py -m ruff check $test
& $py -m ruff format --check $test
& $py -m mypy $test
& $py -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
foreach ($suite in 'cache_exclusion','distribution') {
  $dir="evaluation/dependencies/$suite"
  $env:MYPYPATH=$dir
  $env:COVERAGE_FILE=Join-Path $env:TEMP ("rg-suite-"+[Guid]::NewGuid()+".coverage")
  & $py -I -B -m coverage run --branch --source=$dir -m unittest discover -s $dir
  & $py -I -B -m coverage report -m --fail-under=100
  & $py -m ruff check $dir
  & $py -m ruff format --check $dir
  & $py -m mypy $dir
}
$env:MYPYPATH='.'
$file='evaluation/dependencies/layers/runtime_check.py'
& $py -m ruff check $file
& $py -m ruff format --check $file
& $py -m mypy --platform linux $file
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
openspec.cmd validate --all --strict
git diff --check 8020d3a
git status --short
~~~

## Integrated results

16 planning and launcher tests passed. The sandbox verified 178 requirements, 65 tasks, exact traceability, preserved PRDs and nine negative controls. Strict validation passed all 27 OpenSpec items. The comparison to `8020d3a` found only appended verification status and partial evidence on the two affected backlog entries. The graph, RTM and checkboxes are unchanged. All 673 local Markdown path references checked in changed documents resolved. A limited changed-line scan for private key headers, selected token formats, signed download parameters and private checkout paths found no matches. The scan covers only those patterns.

The final independent engineering review reconciled the task count, receipt limits, release holds and remaining prerequisites. Security review confirmed the bounded two-read metadata policies and static cache limits. The MCP token is signed. The SSE events are not independently signed. No safety exception was granted.
