# Phase 0 security checkpoint

December 21, 2026. Base `7b3c445` on initial-scaffolding. [ADR 0014](../../adr/0014-phase-zero-tracks.md) and [ADR 0015](../../adr/0015-phase-zero-qualification.md) authorize isolated work. Follow the [15 open checks](qualification-followup.md) and [decision log](qualification-followup.tsv). All four active changes use the spec-driven schema. RG-P0-DEPS remains at 13/23, foundation at 5/6, platform and runtime each at 1/3. The nine archived Phase 0 tasks give 29/44 overall. This measures checkboxes, not release readiness.

## What passed

Dependency checks inherit CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1. The [parallel register](parallel-tracks.md) lists the separate foundation requirements and graph. Each change below contributes partial evidence. Independent Codex reviewers checked the results. No new service, production dependency, API, grant or schema was introduced.

| Task | Previous behavior or missing evidence | Verified result |
|---|---|---|
| 2.4 | Publication signatures alone could not identify build inputs. | [Native-39](native-39/REPORT.md) binds 17 CI ZIPs to their run metadata. Eight pairs matched. Both zstandard packages had different archive hashes. Three pairs lack downloadable build evidence. |
| 2.5 | The [original contracts image](image-inventory/python.md) delivers affected Requests through pip. Staging accepted host networking. An ambient startup module ran during local schema checks. | [Staging and isolated layout](image-inventory/without-pip.md), 1753de9, d629872, 4fdb997. Reject changed configuration before writing. Removed installed pip and the bootstrap wheel in a separate static build. Original held. |
| 3.4 | A synthetic stale copy of a reader grant let a withdrawn reader through on an initialized session. | [MCP-48 with the v1 issuer](mcp-sessions/times.md), dd6bb46. Using the live map yielded 12 pre-dispatch denials and two permitted reads. The original signed session and closure checks still pass. |
| 4.2 | The offline target kept a rejected checkpoint and blocked a corrected same-ID retry. Three invalid dispatch or fence inputs passed. | [Recovery](../../../evaluation/dependencies/recovery/multi.py), b10c39d. Seven failing cases now pass. Validate the isolated candidate before inserting. Refuse unrepresentable dispatch IDs and fences. |
| Foundation 1.3 | Three malformed start times passed. The CLI accepted six budget increases. A checkout policy change missed the foundation job. | [Issuer, CLI and build](../../../openspec/changes/rg-p0-foundation/qualification.md#local-token-and-budget-boundaries), b16831a and 4b87d27. Nine regressions pass. The local path filter check now includes checkout rules. |

The [offline replay](../../../evaluation/dependencies/recovery/test_multi.py) adds a one-entry map and repeats authorization and JSON decoding on successful import. Missing reads, foreign evidence, overcommitment and receipt conflicts left only Bravo present. A corrected Alpha import with one receipt returned 24 spent, 11 reserved and 65 available. Two preexisting owners survive a conflict. A withdrawn grant prevents insertion. Independent review checked four additional rejections and retries and 60 CLI budget boundaries. The [durable controller](recovery-multi/CONTENTION.md) still allows one dispatch per owner. The evidence covers no concurrent database upgrade. Withhold the candidate adapters to roll back and keep the previous records intact.

## Verification

On Windows, PowerShell 7 and CPython 3.12.10, use the frozen development environment in the [foundation guide](../../../openspec/changes/rg-p0-foundation/qualification.md#reproduce). Run the separate [MCP](mcp-sessions/times.md#reproduction), [artifact](native-39/REPORT.md#offline-replay) and [image](image-inventory/without-pip.md#replay-from-the-49e-cache) replays under their documented prerequisites. For local coverage run each directory separately from the project root.

~~~powershell
$py='.venv/Scripts/python.exe'
$env:COVERAGE_FILE="$env:TEMP/rg-security.coverage"
foreach ($suite in 'distribution','layers','recovery') {
    $d="evaluation/dependencies/$suite"
    $env:MYPYPATH=if ($suite -eq 'recovery') { '.' } else { $d }
    $files = switch ($suite) {
        distribution { "$d/bundle.py"; "$d/test_bundle.py" }
        layers { "$d/without_pip.py"; "$d/test_without_pip.py" }
        recovery { "$d/multi.py"; "$d/test_multi.py" }
    }
    & $py -B -m coverage run --branch -m unittest discover -s $d
    if ($LASTEXITCODE) {throw 'Behavior failed'}
    & $py -m coverage report -m --fail-under=100 @files
    if ($LASTEXITCODE) {throw 'Coverage failed'}
    & $py -m ruff check @files
    if ($LASTEXITCODE) {throw 'Lint failed'}
    & $py -m ruff format --check @files
    if ($LASTEXITCODE) {throw 'Formatting failed'}
    & $py -m mypy @files
    if ($LASTEXITCODE) {throw 'Types failed'}
}
Remove-Item Env:MYPYPATH
& $py -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
node --test nexus/tests/cli-check.test.mjs
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
$env:OPENSPEC_TELEMETRY='0'
openspec.cmd validate --all --strict
git diff --check 7b3c445
~~~

| Check | Observed |
|---|---|
| Staging, layers and recovery | 7, 13 and 20 tests passed. Changed files covered 160/34, 145/24 and 207/46 statements/branches, all 100%. Eleven adjacent handoff, cutover and switch tests passed. |
| Isolated MCP | Seven closure and four in-process tests passed. 192 statements and 20 branches covered, including 64/4 new. |
| Windows and Ubuntu 24.04 WSL, CPython 3.12.10, uv 0.11.2 | Each passed 102 pytest cases and 41 subtests. Linux covered 715 application statements and 132 branches. Windows included tests and covered 1,438 statements and 232 branches. Both 100%. Frozen lock, installed package compatibility, schema drift, Ruff lint and format and mypy passed. Offline cache-free wheel hashes matched. |
| CLI | Node 24.14.0 passed nine checks. Both README query and node commands returned the intended method and route. The stdin validator returned 0 for four tool calls and 2 for 31 without echoing the input. |
| CI and planning | A local literal and wildcard check of the workflow path list first missed .gitattributes. After the fix six covered paths matched and README alone stayed excluded. This is a local filter check. All 16 planning tests, nine sandbox negative controls, 178 requirements, 65 task mappings and 27 strict OpenSpec validations passed. |

The Windows command for application coverage was `.venv/Scripts/python.exe -B -m coverage run --branch --source=raggard,tests/components,tests/contracts -m pytest -q` with `coverage report -m --fail-under=100`. The Linux run used the [job commands](../../../.github/workflows/foundation.yml) in a fresh unprivileged temporary directory with a verified cached uv binary, LF-normalized inputs and an offline frozen sync. No UI, browser grant or staged Nexus file changed. Retain the [existing journey evidence](../../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md). No live UI test was needed. No hosted model, billed request, login, image launch, submission, release or production action.

The first combined replay set MYPYPATH to the recovery subdirectory, so mypy saw the same file under two module names. Using the project root for recovery and the individual directories for the other two suites fixed the replay. The complete documented sequence then passed. A local audit resolved 575 Markdown path references across changed documents. The changed lines had no matches for the limited private key, access token and temporary download URL patterns checked. The backlog comparison against 7b3c445 found only appended evidence for dependencies and foundation. No edge or acceptance status changed.

## Resume only when prerequisites change

1. **2.4 and 2.5** need supplier evidence, the owner's exact Compose delivery manifest and corresponding source plan, independent license and advisory dispositions, transitive inventory and model/runtime selection. Keep the held image out of execution. Approve a reviewed isolated test profile before evaluating the derivative. Ubuntu fixes remain unavailable for the two tracked items.
2. **3.1 and 3.2** need a safety reviewer to define permitted coverage and an approved worker profile with delegated controls and pinned inputs. Preserve the [host refusal](containment-scope-06/REPORT.md). No alternate route, caching or recursion.
3. **3.4 and 4.2** need the selected issuer and ingress policy, live revocation and audit target, importer and adapter evidence, and a reviewed database mapping for joins, dispatch ownership, receipts and grant history. Preserve the original SQL and synthetic profiles.
4. **5.1 and 5.2** need asset qualification, a decision on the revoked provider authorization with verified billing, two independent human labelers and adjudication, and an approved Linux 8-vCPU, 32-GiB SSD reference host or explicit protocol amendment. Keep spend at $0.
5. **6.1 and 6.2** need complete independent review, then the exact accepted digest, approver and time. **Foundation 1.3** still requires accepted build inputs, interface equivalence and green hosted CI on a submitted revision. Obtain explicit push and PR authorization first.
6. **Platform 1.2–1.3 and runtime 1.2–1.3** remain downstream of dependency qualification and their respective matched inputs, workers and provider clearances. Retain the [individual comparison prerequisites](qualification-followup.md#remaining-parallel-work). No winner or production gate can be inferred.
