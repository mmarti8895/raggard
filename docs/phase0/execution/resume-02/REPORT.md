# Phase 0 continuation evidence

Recorded 2026-12-04 America/New_York / 2026-12-05 UTC. **RG-P0-DEPS is blocked and incomplete; no production implementation gate is accepted.** This continuation adds bounded dependency experiments for CORE-009, CORE-011, CORE-012 and HUB-024. All 170 product requirements retain their existing acceptance status.

The owner confirmed OpenAI API access and explicitly set evaluation spending to **$0**. The lead selected the current development host, as delegated. Its 12 CPUs and 14.93 GiB RAM support these synthetic checks but do not satisfy the approved 8 vCPU / 32 GiB reference benchmark. No model, embedding or paid provider calls occurred. Additional directions for an admin budget UI and encryption at rest/in transit are recorded in [owner-decisions.md](owner-decisions.md), pending explicit contract and acceptance specification.

## Observed verification

| Check | Result | Actual evidence and scope |
|---|---|---|
| Recovery and planning | PASS | [Baseline](planning-baseline.json): 170 requirements, 42 tasks, all eight negative planning controls rejected. Recovery specialists reported all 280 prior execution-manifest entries matching before continuation edits. Historical manifests remain unchanged. |
| Full candidate environment | PASS | Exact unchanged 71-package hash lock installed wheel-only into `/tmp`; [pip check](candidate-pip-check.json) exits 0; [installed distributions](installed-python-inventory.json) retained. No global install or automatic version change. |
| Wheel integrity | PASS | [Inventory](../../dependency-results/wheel-artifacts/python-artifact-inventory.json): all 71 selected wheel byte hashes, identities, WHEEL metadata and RECORD contents checked. Collector tests pass 13/13, including controls under optimized Python. |
| License/distribution acceptance | BLOCKED | 86 embedded license/notice files collected; sqlite-vec's embedded notices remain absent. [Exact source licenses](../../dependency-results/sqlite-vec-license/sqlite-vec-license-evidence.json) recovered with release/wheel/native byte correspondence. Collector exits 2; no redistribution or complete native/vendored license approval. |
| PostgreSQL namespace behavior | PASS | [Paired real-server evidence](../../dependency-results/postgres-tests/evidence.json): adapter 3.1.1 fails 62/128 assertions; adapter 3.1.3 passes all 128, both with zero errors/skips. Independent sync/async sample reproduces four failures on old and six passing cases on fixed. No pool, vector, RLS or checkpoint-durability claim. |
| DSPy response-cache and serializer experiment | PASS | [Final seven scenarios](../../dependency-results/dspy-cache/run-05/evidence.json): both default/late-disable controls fail the intended cache-absence assertion; four disabled-cache scenarios and serializer control pass. Independent approved-context rerun reproduces all seven expected outcomes. Source hashes and syscall observations retained. |
| Evidence helper regressions | PASS | [Integrated checks](regression/): 13 wheel cases, 15 cache-source/guard cases, 16 trace-checker cases and 20 detected safeguard mutations. License checker passes 12 cases under optimized Python; six failures reproduce against its old version. |
| Prior dependency regression in the full environment | PASS | [SQLite](regression/sqlite-candidate.json): 128/128 pass. [MCP off](regression/mcp-candidate-off.json): intended three failures; [MCP on](regression/mcp-candidate-on.json): all nine subcases pass. These remain upstream configuration tests, not product authorization proof. |
| Independent review | PASS | Native reviewer applied installed gstack test-audit, reproduced meaningful negative controls and resolved F1, F2 and F3 after correction. [Review evidence](independent-review/) retains its raw results and report. Final integration/trail verification is recorded there separately. |
| Owned test-server shutdown | PASS | [Stop retry](postgres-stop-retry.json): exit 0; PID file and Unix socket absent. Synthetic data is retained in the temporary evaluation directory. |
| Secret scan and triage | PASS within scanned scope | [Raw redacted scans and independent triage](secret-scan/REPORT.md): scans exit 1 with eight worktree and three local-history candidates; all are verified artifact/source hashes or a public example. No reported real credential, no suppression; remote-only history was not fetched. |
| Reference benchmark and production acceptance | BLOCKED | No qualifying reference host or frozen model/corpus exists. DiskCache reachability, OS containment and complete runtime/native/model/image license/security qualification remain unresolved. No performance score or production completion is claimed. |

## Review corrections

F1: the wheel collector initially accepted absent WHEEL/RECORD files. Four new behavioral cases failed against the preserved version. The corrected collector rejects those inputs, and all 71 actual wheels pass its structure checks.

F2: the trace checker and gate helper used assertions that optimization removed; several gate cases also changed more than one discriminator. Explicit failures and independent one-property controls now preserve checks under `-O`. The original real DSPy fixture, runner and source manifest did not change. Negative helper controls, gate mutations and the final trace were independently rechecked.

F3: the source-license verifier treated its supplied manifest as the required file set and could claim recovery with no license entries. It now requires the exact reviewed source set, paths, commit, Git blobs, sizes and SHA-256 values. The same 12 CLI tests give six assertion failures on the old verifier and zero on the correction. This validates evidence completeness, not legal license approval.

## Decisions and boundaries

Pstack supplied the implementation workflow, behavioral TDD, blast-radius analysis, native delegation and append-only evidence trail. The lead integrated the repository; specialists owned separate temporary directories. At most four native agents were active, including the lead. Installed gstack engineering-plan review and independent test audit were applied at verification checkpoints. No browser application, release build or comparable performance workload exists here, so browser QA and benchmarking are not claimed as passed.

Principles applied: Prove It Works through actual paired runtime controls and independent reproduction; Sequence Work into Verifiable Units through separate recovery, artifact, cache, PostgreSQL and review units. The [plan](plan.md) and [decision trail](../../decisions.tsv) preserve scope and rationale.

The existing 71-package lock is unchanged. The only new native evaluation candidates were exact PostgreSQL/libpq archives extracted into `/tmp`, without installation or maintainer scripts. Local linking and startup failures are retained in `native-*.json` and `postgres-*.json`. The first process limit was insufficient for this desktop user's existing threads; the corrected child limit used the observed baseline plus 64 and did not change a global limit. These are finite synthetic evaluation bounds, not production isolation controls.

Sandbox DNS, async/thread and Unix-socket failures remain setup failures. Narrow approved execution contexts allowed the same bounded experiments. A rejected schema-deletion attempt was replaced with retaining synthetic schemas; shutdown succeeded without deleting data. No unresolved automatic-approval rejection prevents this handoff.

The report distinguishes denied urllib3 import capability probes from successful egress. The audit hook still rejects before bind; the syscall trace showed no Internet endpoint operation. Python hooks cannot enforce every native operation, so OS containment remains unqualified. DiskCache remains flagged and unwaived; optional recursion and product caching remain disabled.

## Persistence and next work

[evaluation/dependencies/RESUME-02.md](../../../../evaluation/dependencies/RESUME-02.md) contains durable reproduction instructions. [integration-map.json](integration-map.json) maps frozen temporary source paths to repository copies and the losslessly compressed syscall trace. Historical reports/manifests preserve their original context; current status lives in [tasks/STATUS.md](../../../../tasks/STATUS.md), the backlog and the traceability ledger.

The remaining work is not declared complete because a host or model input is unavailable. RG-P0-DEPS must still close native/vendored/image/runtime/model inventory, notices and scans, remaining DiskCache caller reachability, OS containment, driver/pool/index compatibility and replacement evidence. The next engineering unit should qualify exact runtime assets and their containment boundary before any recursion enablement. Model-dependent trials require an exact permitted no-cost model/embedding setup; paid calls stay disabled. A reference run needs a qualifying Linux host or an explicitly approved protocol revision. The gaming PC has not been accessed and its resources are unknown.

RG-P0-PLATFORM and RG-P0-RUNTIME remain dependency-blocked. RG-GATE-IMPLEMENT remains closed. This is a security and qualification boundary, not a successful phase-completion claim. No application code, push, merge, deployment or publication occurred.
