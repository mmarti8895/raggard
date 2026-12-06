PR type: application

# Pre-Landing Review: 2 issues (2 critical, 0 informational)

RG-P0-DEPS-REVIEW-05 is an independent report-only review of the supplied frozen qualification scope, for CORE-009, CORE-011, CORE-012 and HUB-024. No candidate, dependency, runtime, legal, distribution, security, or production acceptance is granted. All verified defects remain blocking.

1. **CRITICAL, confidence 10/10, blocking: yes — frozen postgres/qualify.py:401 (also394,411,421).** The standalone evaluator accepts an edited manifest whose required package labels all refer to one ordinary text file. The predicate compares against caller-supplied version/size/hash and never anchors that profile to the reviewed manifest; executable/libpq hashes are recorded without archived-byte validation. The no-server sentinel probe passed every preflight check and reached initdb dispatch. Pin the reviewed artifact manifests and wheel identities, and bind consumed native bytes before execution. See adversarial/identity_probe.py, identity-probe-result.json and findings.jsonl. This does not invalidate the current real-artifact observations, independently bound by the native collector.

2. **CRITICAL, confidence 10/10, blocking: yes — frozen postgres/qualify.py:509 (also107,478).** Default SIGTERM bypasses Python's finally teardown while native children use independent sessions. After the first literal prepared-case observation, the probe terminated only its evaluator, observed exit -15 and a live owned server with its PID/socket still present, then independently stopped that server. Handle catchable termination with bounded owned teardown and persisted interruption evidence; align the outer timeout grace with the shutdown budget. SIGKILL remains an explicit unavoidable limitation. See interruption_probe.py and interruption-result.json. Reviewer cleanup exited0; final PID/socket are absent and synthetic data is preserved.

Both blockers passed the installed gstack-review-precision read-only evidence gate. Source snapshots are under frozen-source/ so their line anchors remain stable while the owner repairs its worktree. The parent and PG owner received both reproductions. No fixes were made by this review.

## Scope and plan audit

Intent: extend Phase0 dependency qualification through bounded exact-artifact evidence, literal positive/negative behavioral controls, truthful failure classification, and independent review. Bound plan: docs/phase0/execution/resume-05/plan.md; qualification-grounding.md and design/synthesis.md read in full.

Scope Check: REQUIREMENTS MISSING for standalone PG provenance enforcement and catchable-interruption cleanup. Native inventory, PG behavioral cases, and scoped SBOM/advisory artifacts were delivered and replayed. Overall dependency closure remains explicitly out of scope and incomplete. Full evaluator and test sources were read; selected complete JSON artifacts and all generated identity/graph/hash records were programmatically checked. This is the caller's frozen artifact scope, not an all-branch or eventual integrated-tree review. No undeclared production behavior was introduced.

## Verification evidence

Native source 75d7a6405b0d3b6b0bb08a222a9fbefce5074afc3c9ba8b0243361d83fa4e5ad and PG source 5ec9270029273a76e43537fee73217d15ff9d430a805ad6ee7a98b08501422af matched the supplied frozen identities. The native comment-only bridge is recorded separately from historical run hashes; historical source bytes were preserved.

- Native optimized suite: 24 passed; PG optimized suite: 13 passed.
- Native full replay:exit 2 as documented, 74 archive identities, 134 ELF members, 119 notice records, 231 bounded commands and 13 unresolved records. No ldd, candidate import or binary loading occurred.
- PG normal sandbox replay:exit 2/setup_failure, zero behavioral cases, literal Unix bind Operation not permitted. Scoped approved private-socket retry:exit 0 with all 13 expected observations. Prepared empty/error growth and stalled unclosed cancellation remain reproduced dependency defects even though expected-observation cases pass. Marker reset is synthetic session state, not RLS/authorization proof. Final owned PID/socket absent.
- Native historical red controls independently reproduced: 6 tests/3 assertion failures; diversion regression 1 assertion failure. Current suite passes. Historical PG red records inspected, not reexecuted.
- SBOM schema validates with retrieval denied. Invalid component type and omitted identity controls reject. All71 exact Python identities and71 wheel hashes match; all refs resolve;132 package edges match uv.lock and wheel requirements with selected extras. PyJWT crypto is activated by mcp. The synthetic application root dependency row is intentionally omitted by --no-emit-project; this is not application closure.
- Advisory request/response hashes, all 71 identity-to-wheel mappings, and retained alias crossreferences match. GHSA-w8v5-vhqr-4h9v and PYSEC-2026-2447 describe the same aliased DiskCache finding. No vulnerability-absence claim follows from empty rows.
- Retained evidence hash-record audit:2,901 native records and61 PG records checked, zero mismatches. These counts include repeated references, not distinct file counts. Audit only resolves files available on disk; it is not a missing-file completeness claim.

Artifact-audit.json, evidence-integrity.json, native-replay-01/inventory.json, and the PG lab evidence paths in source-evidence-map.json retain results. The first naive review graph comparison rejected the omitted root and activated optional dependency; the extras-aware comparison corrected that review setup and passed. No candidate change was needed.

## Test audit and review trail

The installed review and test-audit preambles ran in spawned report-only mode with isolated state. Telemetry/update/sync/outside-review settings were disabled in that private state root. Both skills' required reading and evidence classification were applied. The installed checkout is Claude-oriented; native Codex review was used per repository policy, with no external provider or model call.

Dispatching 1 specialist: red-team. A fresh native Codex reader combined the red-team and required adversarial lenses under the four-agent cap. It completed with one provenance blocker. Parent core review independently verified it and found the interruption defect. Test fixtures were summary-only for that adversarial reader; the parent read both full test files and audited them. Separate testing/security/performance specialist dispatches and external cross-model coverage were not performed, and are not implied by this report. CODEX_MODE: disabled. External coverage: unavailable by task authorization, not completed by native review. The gstack workflow was adapted to the frozen source scope and report-only ownership; no claim of an unmodified full interactive skill workflow is made.

ADVERSARIAL REVIEW SYNTHESIS: provenance blocker confirmed by fresh reader plus parent; interruption blocker unique to parent live probe; outside voice disabled. Native/SBOM/advisory no concrete findings. This is not a clean final integrated-tree review.

Test audit: 0 retirement candidates; all 37 tests retained. Production/test LOC removed: 0/0. See test-audit.md and sidecar. Historical native WAL file-limit change from 8 MiB to 256 MiB was a documented setup correction: WAL creation failed, not a behavioral pass; finite limits remain. This reviewer changed no gate, expectation, timeout or source file.

Gate edits: none — explicit no-edit source brief; both defects returned to the lead for repair. Status: DONE_WITH_CONCERNS; scoped review complete, candidate landing blocked. Recommended next task: repair both PG defects, retain failing-before evidence, then fresh independent review/replay of corrected hashes and final integration.
