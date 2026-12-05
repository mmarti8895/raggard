# Raggard execution status

Updated 2026-12-04 America/New_York / 2026-12-05 UTC. Current phase: **Phase 0 empirical qualification — blocked, not complete.** Architecture approval remains recorded in [the approval record](../docs/phase0/execution/architecture-approval.json). RG-P0-DEPS has additional partial observed evidence. RG-P0-PLATFORM and RG-P0-RUNTIME are dependency-blocked; RG-GATE-IMPLEMENT remains closed.

## Current owner decisions

OpenAI API access is available, with **$0 evaluation spending**. Paid model and embedding calls remain disabled. The lead selected the development host for local checks as delegated; no gaming-PC access is assumed. This host has 12 CPUs and 14.93 GiB RAM, below the approved 8 vCPU / 32 GiB reference benchmark. No reference target changed.

The owner subsequently selected **ChatGPT Pro OAuth for local evaluation** and deferred provider `max_output_tokens` testing on that route. The $0 paid allowance remains unchanged. [OAuth readiness](../docs/phase0/execution/oauth-03/REPORT.md) records public discovery HTTP 200, two specialist designs and independent review. The owner enabled full session access and directed continuation. [The current plan](../docs/phase0/execution/oauth-04/plan.md) prepares the selected one-shot evaluator and synthetic security tests. Browser automation remains unavailable, so the reviewed evaluator will use a manual same-host sign-in link. No account grant, model catalog or inference is yet observed. Credential/callback controls and subscription-only billing must pass before use. Production output-cap acceptance remains pending.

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
   The scoped `RG-P0-OAUTH-03` recovery record is [task.json](../docs/phase0/execution/oauth-03/task.json). Resume its one-shot evaluation only after the browser prerequisite and independent review conditions are satisfied. Its design selection is not dependency or production approval.
4. Once RG-P0-DEPS is actually accepted, run RG-P0-PLATFORM and RG-P0-RUNTIME against identical frozen fixtures on a suitable host. Record measured results and independent review.
5. Stop at RG-GATE-IMPLEMENT for explicit acceptance of the empirical decisions. Then incorporate the budget-UI and encryption intake through reviewed contracts/requirements before implementation.

Temporary environments remain under `/tmp/raggard-execution` and `/tmp/raggard-resume-02`; they are disposable. The temporary PostgreSQL server is stopped, with data retained. No real credential, application implementation, automatic framework upgrade, remote push, merge, deployment or publication occurred.
