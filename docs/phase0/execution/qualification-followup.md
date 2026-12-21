# Phase 0 qualification checkpoint

**Historical checkpoint.** The [December 21 register](../PRODUCTION_READINESS.md) supersedes the next actions below. The [private staging option](image-inventory/runtime.md) omits the held checker. The [two-read controller](recovery-multi/JOINS.md) extends the single-dispatch lab and the [MCP stream test](mcp-sessions/stream.md) covers withdrawal before tool return. No production approvals changed.

December 20, 2026, base d503976 on initial-scaffolding. [ADR 0014](../../adr/0014-phase-zero-tracks.md) and [ADR 0015](../../adr/0015-phase-zero-qualification.md) permit local work while retaining all [production dependencies](../../../tasks/dependencies.yaml). No change to those edges, the signed decisions or the approved requirements. The [parallel register](parallel-tracks.md) gives the original task owners and requirements. [Decisions](qualification-followup.tsv) record this pass.

The four active spec-driven changes have **20 of 35** boxes checked. Including the nine archived rg-p0 tasks gives **29 of 44**. Counting the separate 14-task CLI change gives 43 of 58. These are checklist ratios. No production approval follows. The 15 open boxes still require the inputs below.

## Outstanding dependency checks

All rows in this section belong to [RG-P0-DEPS](../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024. Preparation 7.1 through 7.6 and prior passing cases remain valid within their original scope.

| Task | Verified evidence | What unlocks acceptance |
|---|---|---|
| 2.4 | [Native-38](native-38/REPORT.md) recovered the missing MPL-1.1 reference and matched 15 common texts. The Noble libxml2 finding is now confirmed as deferred. | Release owner must identify the exact bundle and source delivery. Obtain upstream vendored build records, binary advisory decisions and independent notice review. Preserve [publication limits](native-37/REPORT.md), disabled optional modules and historical exclusions. |
| 2.5 | [All 25 image layers](image-inventory/members.md), [seven build input investigations](image-inventory/REPORT.md) and [tokenizer attestations](assets-49a/signatures.md). The [Python image](image-inventory/python.md) includes a Requests version in an affected range. | Require a reviewed remediation or supplier disposition, authenticated image builds, completed transitive SBOM and notices, and a final runtime and model selection. [Potion attribution](assets-49a/REPORT.md) requires upstream confirmation. No automatic upgrade or execution. |
| 3.1 | [Cache caller inventory](cache-24/REPORT.md) remains the permitted static baseline. | The [host rejection](containment-scope-06/REPORT.md) remains binding. Security review must establish permitted coverage of the untested caller paths. No retry by another route. |
| 3.2 | [Guest preflight](distribution/worker.md) is separate from the database lab. | After 3.1, obtain an accepted sandbox decision, delegated host controls, verified hypervisor closure and pinned controller and worker before any isolation runs. No host provisioning in this pass. |
| 3.4 | [Two MCP subjects](mcp-sessions/REPORT.md) failed six unauthorized requests without dispatch. Preserve [DSPy source matches](dspy-metadata-09/REPORT.md), [Singer separation](singer-resolution-08/REPORT.md) and [optional Graphiti exclusion](compatibility-04/REPORT.md). | Supply reviewed local issuer and ingress configuration, live revocation, audit and streaming target, selected importer contracts and upstream build evidence. No inference, external identity or optional service activation. |
| 4.2 | [Two pending reads](recovery-multi/REPORT.md) carried seven prior reserved units. [Two real PostgreSQL runs](recovery-multi/CONTENTION.md) demonstrated the single-dispatch revocation, rollback and commit races after restart. | The reviewed controller has one dispatch per owner. Require the selected parent versions and reviewed durable multi-dispatch and join mapping, policy history and receipt ownership. Two simulated reads cannot prove multi-ledger recovery. |
| 5.1 | [Draft cases](labels/README.md) and offline evidence only. | After 2.5, resolve the billing hold and prior revoked OAuth with the owner. Require qualified assets, fresh private families, two independent human reviewers and adjudication before freeze. No new sign-in or prompt. |
| 5.2 | [Local-only protocol](labels/protocol.md) preserves all thresholds. | Provide a Linux 8-vCPU, 32-GiB SSD machine and approved access method, or explicitly approve a reviewed protocol revision. The [WSL guest](assets-49b/REPORT.md#reference-host-decision) does not qualify. |
| 6.1 | Independent reviews below cover separate units. | Review the complete selected set once the preceding artifact, policy, compatibility and replacement evidence exists. No waiver. |
| 6.2 | Backlog, status, traceability and the planning checks are reconciled for partial progress. | After 6.1, reconcile the actual acceptance decision, approver, time and digest. RG-P0-DEPS is blocked. |

## Remaining parallel work

| Change and task | Actual boundary |
|---|---|
| [Foundation 1.3](../../../openspec/changes/rg-p0-foundation/qualification.md#reviewed-local-build-and-immutability) | Windows and Ubuntu produced an identical wheel. Review exact build inputs and obtain green hosted CI on the submitted revision. A PR and push require explicit authorization. Preserve the integration parity requirements. |
| [Platform 1.2](../../../openspec/changes/rg-p0-platform/tasks.md) | Requires accepted dependencies, authorized providers, frozen labels and reference host. [Preliminary retrieval](../platform-results/README.md) has no scored winner. |
| Platform 1.3 | After 1.2 require independent scoring and reviewed subsystem ADRs under the 80-point rule. |
| [Runtime 1.2](../../../openspec/changes/rg-p0-runtime/tasks.md) | Requires RG-P0-DEPS and qualified persistence and workflow contracts. Compare the actual engines with matched joins, restart, cancellation and rollback. |
| Runtime 1.3 | Requires provider and worker clearance, fallback and mediation evidence and the durable comparison for the reviewed decision. [Preliminary broker checks](../runtime-results/REPORT.md) remain separate. |

## Review and replay

- Independent Codex review reproduced the budget increase, SQL limit violation, comparison mutation, masked serialization and budget reuse failure. Regressions passed on the revised adapter. The packaged CLI accepted the permitted request and denied caller identity and paid overrides. No UI or workspace path changed. Reuse the [live journey](../../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md).
- Independent reviewers checked all 131 notice entries, all three image ledgers, the parent layer identities, the source comparisons, the MCP control sequence, 60 additional receipt combinations and the database blocking evidence. The lead replayed the image, package, tokenizer and source checks. Review added an explicit PostgreSQL keyring check and the OCI manifest media type.
- The Windows launcher originally failed with WinError 2. At b18181f it accepts the installed native Codex binary while retaining the legacy command. A synthetic write to an empty temporary directory was denied under the native read-only policy. Three initial launcher tests failed before the change. Review added a checkout-local executable rejection test. There is no retry after refusal or timeout. This check covers the planning sandbox only.
- Run the [qualification commands](../../../openspec/changes/rg-p0-foundation/qualification.md), linked evidence replays and the following in the checkout root. UTF-8 mode is required for the graph tests on this Windows host.

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$env:COVERAGE_FILE="$env:TEMP/rg-sandbox-more.coverage"
$py='.venv/Scripts/python.exe'
& $py -B -X utf8 -m coverage run --branch -m unittest scripts.test_sandbox scripts.test_tracks
& $py -m coverage report --include='*sandbox.py' -m --fail-under=100
& $py -m ruff check scripts/sandbox.py scripts/test_sandbox.py
& $py -m ruff format --check scripts/sandbox.py scripts/test_sandbox.py
& $py -m mypy scripts/sandbox.py scripts/test_sandbox.py
python -I -B scripts/sandbox.py
openspec.cmd validate --all --strict
git diff --check d503976
~~~

The 16 graph and launcher tests passed. Both launcher files covered all 102 statements and 14 branches. The sandbox verified 178 requirements, 65 tasks, exact RTM, preserved PRDs and nine negative controls. All 27 OpenSpec items passed strict validation. The integrated checkout passed 15 recovery and 11 related tests with all 190 statements and 42 branches covered in the three changed recovery files. All 618 local Markdown path references checked across affected files resolved. The backlog comparison against d503976 found only evidence and remaining-work edits. No paid use, publication, remote submission, merge, archive or deployment.
