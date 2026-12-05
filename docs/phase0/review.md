# RG-P0-REVIEW — Phase 0 engineering checkpoint

Target: `/home/mars/Desktop/projects/raggard/ARCHITECTURE.md`, `DEVELOPMENT_PLAN.md`, `DEFINITION_OF_DONE.md`, `SECURITY.md`, `docs/adr/`, `docs/contracts/`, `docs/threat-model/`, `docs/traceability/`, `tasks/backlog.yaml`, `tasks/dependencies.yaml`, `tasks/STATUS.md`, `docs/phase0/`, and `scripts/verify_planning.py`.

Status: final independent review of the integrated Phase 0 artifacts; five findings resolved after parent corrections and reviewer rechecks. Reviewer is the native Codex review agent. Repository and global state are read-only; this report is the sole permitted write. Both PRDs and AGENTS.md were read, along with the installed gstack `plan-eng-review` skill and its preamble/review sections. No application code, packages, benchmarks or runtime acceptance suites were created or executed.

## Scope and decision record

The parent explicitly selected all Phase 0 artifacts and authorized a read-only checkpoint with findings returned for correction. Scope accepted as-is. No feature cut, runtime remedy or security exception is approved by this review. The architecture contains twelve named module groups, with three deployment worker/gateway roles rather than twelve services. Documentation file count is not a justification for dropping PRD obligations. The modular-monolith arrangement is retained for review; production adoption remains conditional on empirical gates.

Global preamble, brain cache, telemetry, learning, review-log and task artifact writes were not run because the caller forbids them. No outside model/process or further subagent was launched. Outside voice coverage is unavailable under the caller's bounded native-only review instruction. This review uses the skill's report-back route and earns no persisted gstack dashboard credit.

## Findings and re-review

1. **[CRITICAL] (confidence: 8/10) `docs/contracts/workflows.md:23` — Human decision outcomes do not have separate transitions.** The previous paragraph permits `approve`, `deny` and `request_info`; this paragraph says the decision transaction “enqueues resume atomically.” It does not condition successor dispatch on approval. A future implementation could resume an approval-dependent branch after denial or request for information while satisfying the written transition. Define distinct transitions: approval may resume after all rechecks, denial terminates or follows a declared denial path, and request_info remains blocked pending a new reviewed proposal. Add outcome-specific acceptance assertions. This is a planning defect, not an observed executable bypass. Disposition: RESOLVED. Current workflows.md:23 now defines distinct approve, deny and request_info transitions and denies authority to request_info.

2. **[INFORMATIONAL] (confidence: 9/10) `docs/contracts/domain.md:71` — Unconditional pause wording obscures the unapproved clock change.** “Active execution time pauses while waiting” appears before the qualification that the interpretation is proposed. ADR 0004 explicitly retains the literal root deadline until approval, as does the workflow contract. Repeat the same conditional fallback at this shared contract to prevent implementation from selecting the permissive sentence in isolation. Clock policy itself remains an owner decision; this review does not approve it. Disposition: RESOLVED. Current domain.md:73 retains the literal root deadline until explicit ADR 0004 approval.

3. **[INFORMATIONAL] (confidence: 9/10) `docs/contracts/domain.md:12` — Workflow usage example omits its mandatory version pin.** `WorkflowInvocation(workflow_id=workflow_id, input=event)` conflicts with `interfaces.md:9`, which requires an exact version. Include an explicit version in the example. Disposition: RESOLVED. Current domain.md:12 pins workflow version 1.0.0.

4. **[CRITICAL] (confidence: 9/10) `scripts/verify_planning.py:97` — Completion validation does not enforce the documented verified state or actual gate ancestry.** Evidence is checked only for `done`; `DEVELOPMENT_PLAN.md` requires command evidence for `verified` too. Line 99 accepts any nonempty dependency list as an implementation gate, even one pointing only at a planning task. Enforce documented state values, evidence for verified/done, and required transitive approval/platform/dependency gate ancestors for production tasks. Add mutation cases that remove required ancestors while retaining an unrelated dependency, and that mark a task verified without evidence. Static graph validation remains distinct from human review of evidence truth. Disposition: RESOLVED. Current validator lines 108–111 enforce valid states and verified/done evidence, lines 134–146 enforce mandatory transitive gates, and lines 204–220 exercise the regressions.

5. **[CRITICAL] (confidence: 9/10) `tasks/backlog.yaml:442` — Component completion originally depended on descendant features.** The first task graph was syntactically acyclic but foundation acceptance required published nodes through later APIs/UI; similar whole-requirement checks appeared in authorization and interfaces. This could block every successor or induce false completion claims. Fix by assigning component behavior to owned fixture-backed tests, handing full behavior to a later integration task, and separating early OS isolation from recursive execution that needs interfaces. Disposition: RESOLVED after re-review of the 42-task graph: component tasks declare their stage and integrated owner, `RG-P0-RECURSION` follows interfaces and isolation, and `RG-P0-ACCEPTANCE` follows every component plus evaluation/security. Final closure check confirmed evaluation owns/runs tests/evaluation/test_metrics.py and hands reusable results to the later integrated acceptance owner.

These were defects in planning artifacts, not demonstrated runtime exploits. Finding locations identify the reviewed area; earlier line numbers shifted during correction. No unresolved planning defect remains in the final reviewed state. Owner decisions and empirical gates below remain blockers.

## Architecture review

Candidate A and B were independently inspected. A hides transactional ownership in resources, nodes, execution and workflows. B introduces an immutable universal plan and interpreter with additional schema and runtime lifecycle obligations. A's selected shape is justified for a fixed typed DAG on a modular monolith. The grafts from B—current-policy checks, conservative source lineage and digest-bound publication—are valuable without adopting its interpreter. The 27/30 and 25/30 figures are design judgments, not measured quality. The source candidates and synthesis preserve that distinction.

No unnecessary microservices, competing source registry, provider-specific public types, global mutable prompt, ambient sandbox authority or duplicate orchestration framework is required. One policy model owns permission semantics; repeated checks enforce it at different trust boundaries. No current application callers exist, so proposed shared abstractions are not credited with measured line savings.

Exact schemas are deliberately not complete: the contracts provide owned operations, required field inventories, states, parity and transaction semantics; generated OpenAPI, JSON Schema and SQL migrations are deferred. This can support architecture approval, but cannot be described as an implemented or executable API contract. Foundation work now explicitly owns generated schemas, schema drift checks, package configuration and lockfile creation, and must materialize and test them before adapters/UI depend on them.

## Code quality review

The only executable reviewed artifact is the dependency-free planning validator. Its canonical requirement/backlog inputs and generated RTM avoid a manually synchronized human matrix. A second dependency file is checked against backlog. The gate/evidence weaknesses above were corrected and mutation-tested. The validator establishes structural consistency, not the truth of evidence or human approval. An arbitrary evidence string can never authorize implementation. Future application structure remains a proposal, so no claim is made about runtime code quality, test coverage or measured complexity.

## Test review and flow map

No installed project test framework or product tests were found. Pytest commands in the plan are future verification, not executed tests. Runtime coverage is unimplemented. Planned behavior is traced below; `PLANNED` does not mean tested.

```text
Ingress -> identity/schema/scope -> run pins -> atomic budget -> broker
  | invalid/hidden/expired        | missing binding          | exhausted
  +-> sanitized denial           +-> no dispatch            +-> partial/stop
Broker -> connector/retrieval/provider -> evidence/schema/current policy -> release
  | timeout/ambiguous usage                | revoked/invalid
  +-> retain reservation; bounded retry    +-> withhold dependent text
Source wizard -> validate/preview/map/sample -> publish snapshot+cursor
  | invalid/denied/drift                      | crash/lost lease
  +-> actionable redacted error/quarantine    +-> fenced idempotent recovery
Node author -> package/test/review -> immutable publish/rollback -> isolated invoke
  | edited package/stale receipt             | generic query
  +-> invalidate receipts                    +-> no node context loading
Workflow -> typed DAG -> isolated parallel children -> mapped handoff -> approval
  | cycle/schema/permission         | missing/revoked             | deny/info
  +-> reject before dispatch        +-> halt dependents          +-> terminate / remain blocked
```

Headless integration is required for identity, RLS, live revocation, database reservations, leased publication, real adapters and crash recovery. Browser E2E is required for source setup, node authoring/review/rollback and human decisions, including stale revisions, rapid resubmit, session expiry and interrupted polling. Evaluation is required for retrieval, grounded claims and all five templates. Fixture-only success cannot certify real backend or provider behavior.

Proposed approval test value: protects=only approved decisions release approval-dependent steps; fails_when=deny or request_info enqueues runnable successors; why_new=no executable workflow tests exist; seam=none; no_claim=provider or sandbox safety.

Proposed validator mutation test value: protects=verified evidence and production gate ancestry; fails_when=state or dependency edits bypass required prerequisites; why_new=original self-tests covered neither case; both are now exercised; seam=none; no_claim=truth of human approval or runtime evidence.

Tests to retire: none. No standalone QA artifact or task JSONL was persisted because those global paths are forbidden. These test recommendations describe future behavior; only validator mutation tests were executed.

## Performance review

No measured performance claims are made. The single root budget row serializes dispatch and repeated authorization increases database work; at ten concurrent simple queries this is an explicit correctness tradeoff, not a demonstrated bottleneck. Benchmark before changing it. Ready-job indexes, scope-bound pagination, bounded outputs, worker CPU/memory/time limits and no network I/O inside transactions are specified. Separate cold/warm, retrieval/generation and connector latency, record timeout treatment, and retain the 100k/1M distinction.

No additional performance defect is established from the current proposal. Empirical quality, latency/cost, usability and restore gates remain blocked until executed.

## Evidence and limitations

Read-only checks confirmed both current PRDs match their recorded normalized SHA-256 values. Retained original snapshots match the pre-normalization hashes, and the exact permitted naming transformation reproduces both current PRDs byte for byte. All numbered requirement statements and priorities match their PRD rows. The final inventory contains 170 requirements, all specified-not-implemented, and includes numbered requirements, normative prose, scenarios, constraints and metric gates. At the interim checkpoint, the decision TSV had six complete rows with the six declared columns and records failed initial validation, proposed architecture, and blocked empirical gates honestly. No tracked architecture history exists to analyze for regressions/reverts. The integrated security model contains 42 threats with negative oracles and explicit residual risks. Final STATUS and decision-trail completion rows remain the parent integration step after this report, rather than pre-claimed evidence.

## Corrective tasks completed by parent

- T1 (P1, resolved): specify and test approve/deny/request_info transitions in workflow contract and acceptance inventory. Estimated documentation effort: human ~30m / agent ~10m; assumes no runtime implementation.
- T2 (P2, resolved): align domain approval-clock wording and versioned workflow example with the existing ADR/interface requirements. Human ~10m / agent ~3m.
- T3 (P1, resolved): strengthen validator state/evidence/gate checks and mutation tests. Human ~1h / agent ~20m; estimates assume existing inventory structure remains stable.

- T4 (P1, resolved): split component/integration acceptance and recursive execution; assign test ownership and handoff. No product implementation was performed.

## Executed verification

Reviewer ran a read-only in-memory load of `scripts/verify_planning.py --self-test`, suppressing only the existence check for `docs/phase0/review.md`, because the parent has not yet copied this report there. Exit code: 0. All eight mutation cases were rejected: missing requirement, priority downgrade, cycle, unknown requirement, false completion, false verification, invalid status and approval-gate bypass. The same run verified all 170 requirements, 42 ordered tasks, delivery/full-acceptance mappings, mirrored acyclic dependencies, original/normalized PRD preservation and exact generated RTM. This is NOT an ordinary unmodified validator pass; the parent must run the ordinary command after saving the report.

Additional read-only graph assertions passed: every component is an ancestor of integrated acceptance; each component's pytest file is within its ownership. The graph's mandatory gates are architecture, dependency due diligence, platform bake-off, runtime suitability and explicit implementation approval. P1/P2 behavior follows P0 release readiness and is not required to falsely complete the P0 gate.

Comment Sicko checkpoint: read `/home/mars/.codex/plugins/cache/pstack-codex/pstack/0.3.3/skills/no-comments/references/comment-sicko.md` and inspected only `scripts/verify_planning.py`. Python tokenization found zero comments. Touched files: none. Deletion count: zero. MUST KILL flags: none. Skips: none. No code was changed.

The read-only gstack reality-row checker initially rejected four n/a row classifications. After explicitly recording the plan-level checks and their execution limits, the rerun exited 0: `PLAN_REALITY: phase=eng rows=15/15 missing=none verdict=complete`. This checks review-row completeness, not runtime proof.

## Reality and approval-readiness audit

REALITY: premise-table pass Product is a proposal; schema, isolation and execution claims are specifications, not measured runtime facts. ARCHITECTURE.md:1
REALITY: already-done pass No tracked implementation history exists for these new artifacts; remote fetch forbidden by read-only scope. AGENTS.md:1
REALITY: surface-check pass Existing validator CLI is inspected and exercised; future product commands and APIs are explicitly planned, not verified upstream surfaces. scripts/verify_planning.py:172
REALITY: binding-decisions pass Repository-owned decisions and proposed ADRs reviewed; no global cache/log write or presumed approval. docs/phase0/decisions.tsv:1
REALITY: numbers pass Requirement/task counts derived from canonical data; candidate scores are design judgments and performance figures are targets. docs/traceability/requirements.json:1
REALITY: deferred-asks pass All requirements mapped; empirical tests deferred behind explicit gates, with no silent PRD scope cut. tasks/backlog.yaml:1
REALITY: pr-count pass No PR creation or ship wave is in scope. tasks/STATUS.md:1
REALITY: prior-art pass Dependency research records primary upstream evidence; no vendored patch proposed and precise pins/security clearance remain pending. docs/phase0/dependency-research.md:1
REALITY: transaction-semantics pass Plans specify atomic reservations, fixed lock order, fenced publication and outcome-specific approval; crash tests remain unexecuted. docs/contracts/workflows.md:13
REALITY: contract-assumptions pass Cross-repository runtime assumptions require empirical gates before adoption. docs/phase0/platform-evaluation.md:1
REALITY: units pass Budget time/token/cost fields and literal-deadline fallback are explicit; approval-time reinterpretation is not approved. docs/contracts/domain.md:67
REALITY: perf-table pass Protocol completeness reviewed; no benchmark executed and fixed workloads/matched measurements remain future gates. docs/phase0/evaluation-strategy.md:1
REALITY: recall pass Recall protocol reviewed; no search code changed and held-out evaluation remains required before quality claims. docs/phase0/evaluation-strategy.md:1
REALITY: dependency-fallback pass Failed dependency/platform/runtime predecessors block implementation; disabled optional recursion retains safe fallback gates. tasks/STATUS.md:38
REALITY: obligation-tiers pass PRD P0/P1/P2 priorities retained, component ownership explicit and implementation concurrency bounded by repository policy. tasks/backlog.yaml:1

Unverified runtime premises remain the dependency/platform/security/performance gates; none is used to pass this architecture checkpoint as a production readiness review. The modular monolith avoids premature services; one lead integrates parallel work, owners claim tasks before editing, overlapping paths serialize or use isolated worktrees. The size budget is the approved task scope and at most four agents, not an invented line-count target.

## Not in scope

Production implementation, dependency installation, live connections, benchmark execution, publication, deployment, external messages and security-policy approval are outside this checkpoint. Missing empirical gates are valid blockers, not defects to hide by changing status.

## What already exists

Both PRDs, two design alternatives, synthesized contracts/ADRs, dependency research, platform/evaluation protocols and a planning validator are present. No application, migrations, lockfile, Compose deployment or accepted runtime test evidence exists. Future work should reuse maintained libraries behind the reviewed contracts; no parallel orchestration framework is justified by this review.

## GSTACK REVIEW REPORT

| Review | Trigger | Why | Runs | Status | Findings |
|---|---|---|---|---|---|
| CEO Review | Not invoked | Scope/strategy | 0 | Not reviewed | Outside task |
| Outside Review | Native-only instruction | Independent second system | 0 | Unavailable; not persisted | No external coverage |
| Eng Review | plan-eng-review | Architecture/tests | 1 with correction rechecks | Complete; not persisted globally | 5 findings resolved; 0 open planning defects |
| Design Review | Not invoked | UI/UX | 0 | Not reviewed | Future browser implementation |
| DX Review | Not invoked | Developer experience | 0 | Not reviewed | Outside task |

**OUTSIDE COVERAGE:** No external provider review; no clean credit inferred.

**VERDICT:** DONE for the bounded engineering checkpoint. Architecture package is ready for the owner approval gate after the parent persists this report and records the ordinary validator run. This is not architecture approval, implementation authorization or product acceptance. PERSISTED: no global gstack review log; no saved gstack dashboard credit.

**UNRESOLVED DECISIONS:**
- RG-GATE-ARCH remains pending: approve/reject the architecture, contract defaults including explicit source selection, scope reconciliation and ADR 0004 clock interpretation. Identity, distribution/license, deployment/workload, residency/provider policy, finite limits, retention and adjudication defaults require owner decisions. Dependency compatibility/security/license clearance, platform bake-off, runtime isolation/recovery and all product acceptance remain unexecuted gates; no empirical winner or safety proof is claimed.
