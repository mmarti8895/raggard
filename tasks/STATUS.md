# Raggard execution status

Updated 2026-12-04 America/New_York / 2026-12-05 UTC. Current phase: **Phase 0 empirical qualification — blocked, not complete.** Architecture approval remains recorded in [the approval record](../docs/phase0/execution/architecture-approval.json). RG-P0-DEPS has additional partial observed evidence. RG-P0-PLATFORM and RG-P0-RUNTIME are dependency-blocked; RG-GATE-IMPLEMENT remains closed.

## Current owner decisions

OpenAI API access is available, with **$0 evaluation spending**. Paid model and embedding calls remain disabled. The lead selected the development host for local checks as delegated; no gaming-PC access is assumed. This host has 12 CPUs and 14.93 GiB RAM, below the approved 8 vCPU / 32 GiB reference benchmark. No reference target changed.

The owner subsequently selected **ChatGPT Pro OAuth for local evaluation** and deferred provider `max_output_tokens` testing on that route. The $0 paid allowance remains unchanged. After the owner enabled full session access, the lead integrated the [reviewed evaluator](../docs/phase0/execution/oauth-04/REPORT.md). Its 41 OAuth tests and seven memory tests pass from repository paths. Independent review reproduced and closed three defects. Browser automation remains unavailable, so the first live attempt uses a manual same-host sign-in link and performs authorization/catalog checks only. No account grant, model catalog or inference is yet observed. Follow [current task state](../docs/phase0/execution/oauth-04/task.json). Subscription-only billing and production output-cap acceptance remain pending.

The owner also requires an admin-configurable spending limit and data encryption at rest and in transit. [Owner decisions](../docs/phase0/execution/resume-02/owner-decisions.md) records these directions and affected requirements. Contract/ADR and acceptance details must be made explicit before production; the PRD snapshots remain preserved.

## Completed bounded work

- Recovered approved architecture, task graph, manifests and both PRDs. Planning checks preserve all 170 requirement records and 42 tasks and reject eight negative mutations.
- Installed the unchanged hash-locked 71-package candidate environment into a disposable directory; consistency check passed. All 71 selected wheels pass byte, identity, WHEEL and RECORD checks. Embedded licenses/notices were collected, with sqlite-vec's missing wheel notices still unresolved. Exact source-license correspondence is supplemental evidence, not adoption approval.
- Ran actual PostgreSQL namespace controls: 128 tests, 62 assertion failures on adapter 3.1.1 and all 128 passing on 3.1.3. No errors/skips. Independent samples reproduced the defect and fix. The owned Unix-socket-only test server is stopped.
- Ran seven actual DSPy cache/serializer scenarios with synthetic engines and no provider calls. Default and late-disable controls demonstrate real cache activity; disabled sync/async/concurrent paths and serializer controls pass. Independent rerun reproduced the expected outcomes. DiskCache and OS containment gates remain unresolved.
- Integrated behavioral evidence helpers and corrected three independently found defects. Wheel tests pass 13 cases; cache guard checks pass 15; trace checker passes 16; 20 safeguard mutations are detected; license verifier passes 12. Existing SQLite 128-case and MCP nine-subcase controls retain expected outcomes in the full environment.
- Secret scans retained eight worktree and three local-history candidates. Independent triage verified all as hashes or a public example, with no reported real credential or rule suppression.

The lead owns all repository integration. Native specialists used non-overlapping temporary directories, with at most four concurrent agents including the lead. Pstack drove the work and installed gstack skills supplied independent engineering-plan review and test audit. [The continuation report](../docs/phase0/execution/resume-02/REPORT.md) records scope, actual evidence, corrections and limits. [The reproduction guide](../evaluation/dependencies/RESUME-02.md), [traceability ledger](../docs/traceability/execution-evidence.md) and [decision trail](../docs/phase0/decisions.tsv) are repository-owned recovery artifacts.

## Blockers and remaining work

1. DiskCache advisory reachability outside the measured response-cache paths, real worker OS containment and runtime assets remain unqualified. No waiver is granted; optional recursion and product caching remain disabled.
2. Complete native/vendored/model/image licenses, notices, SBOM and security scans remain open. The artifact inventory is not a complete product SBOM or legal approval.
3. Remaining exact PostgreSQL driver/pool/index and broader integration/replacement checks are engineering work, not completed by the namespace matrix.
4. A common frozen model/embedding/corpus configuration is needed for real platform/runtime trials. It must respect the $0 evaluation cap; no-cost local choices still require exact artifact/license/hardware qualification.
5. The current host cannot meet the reference memory requirement. A qualifying host or explicitly approved protocol revision is needed for reference acceptance. The gaming PC's specifications and connection method are unknown.

These are incomplete qualification/security gates. No production requirement is marked implemented and no benchmark score is claimed. Further production work cannot proceed through RG-GATE-IMPLEMENT.

## Recovery order

1. Read AGENTS.md, both PRDs, architecture/plan/DoD/security, RTM, current backlog/dependencies and this status. Inspect Git state without discarding existing changes. The OAuth continuation observed HEAD `bc15cd3`; the lead did not create that commit. Earlier recovery HEAD and untracked-file notes describe historical starting states.
2. Read the [continuation report](../docs/phase0/execution/resume-02/REPORT.md), [owner decisions](../docs/phase0/execution/resume-02/owner-decisions.md) and [integration map](../docs/phase0/execution/resume-02/integration-map.json). Verify the final handoff manifest. Historical manifests are immutable snapshots, not assertions that later edited files still match.
3. Resume RG-P0-DEPS with exact runtime-asset/containment qualification and remaining dependency closure. Preserve the zero-spend decision and security gates. Use the durable test sources, not undocumented temporary state.
   The scoped OAuth continuation is [RG-P0-OAUTH-04](../docs/phase0/execution/oauth-04/task.json). Use the reviewed repository evaluator for a fresh manual browser handoff. Its code verification does not establish live provider, billing, dependency or production acceptance.
4. Once RG-P0-DEPS is actually accepted, run RG-P0-PLATFORM and RG-P0-RUNTIME against identical frozen fixtures on a suitable host. Record measured results and independent review.
5. Stop at RG-GATE-IMPLEMENT for explicit acceptance of the empirical decisions. Then incorporate the budget-UI and encryption intake through reviewed contracts/requirements before implementation.

Temporary environments remain under `/tmp/raggard-execution` and `/tmp/raggard-resume-02`; they are disposable. The temporary PostgreSQL server is stopped, with data retained. No real credential, application implementation, automatic framework upgrade, remote push, merge, deployment or publication occurred.

## Active continuation RG-P0-DEPS-RESUME-05

The lead owns repository integration and the files under docs/phase0/execution/resume-05. Started 2026-12-05T04:18:04.350804+00:00. Native specialists are investigating dependency notices, worker containment and PostgreSQL compatibility without edits. The prior OAuth attempt exited 1 after callback_timeout with zero token, catalog and inference requests. Its terminal receipt is preserved in the continuation evidence. The previous OAuth manifest remains an immutable historical snapshot. Pstack poteto-mode invocation is confirmed by the current host-delivered skill block.

Active isolated writers are RG-P0-DEPS-NATIVE-05 in /tmp/raggard-resume-05/native and RG-P0-DEPS-PG-05 in /tmp/raggard-resume-05/postgres. Each owns only its new evaluation directory and its own evidence directory. The lead owns final integration.

RG-P0-OAUTH-DIAGNOSTICS-05 owns an isolated copy of the evaluator under /tmp/raggard-resume-05/oauth. Scope is bounded redacted callback diagnostics, with validation unchanged. No further live login precedes review.

RG-P0-DEPS-CACHE-05 owns only evaluation/dependencies/cache_containment and its evidence in /tmp/raggard-resume-05/cache. It tests known harmless synthetic payloads in disposable namespaces. Recursion and product caching remain disabled.
