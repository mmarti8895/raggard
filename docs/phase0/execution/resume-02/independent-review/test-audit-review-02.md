# RG-P0-DEPS-REVIEW-02 independent test audit

Status: DONE_WITH_CONCERNS. All three P2 findings are corrected and independently verified; no remaining actionable finding in the reviewed scope. Full Phase 0/product acceptance remains blocked by the explicitly recorded qualification gates. Reviewer changed no repository, candidate, upstream or test source files. Evidence writes are restricted to this audit directory; authorized PostgreSQL samples retained 12 additional uniquely named synthetic schemas without dropping schemas.

## Scope and method

Applied installed `/home/mars/.codex/skills/gstack-test-audit/SKILL.md` in hard report-only spawned mode, using owned GSTACK_STATE_ROOT and GSTACK_LEASE_DIR below `/tmp/raggard-resume-02/audit`. No telemetry, sync, upgrade, gstack-tasks, test deletion, production change, provider call or dependency install was performed. The known gstack-tasks writer was deliberately excluded; no task-helper integration was verified.

Reviewed the artifact inspector, selector, CLI tests, retained selection/inventory/evidence and documentation; cache scenario fixture, runner, manifests and run-03/run-04, then frozen run-05 and added trace/gate helpers. Parent expanded scope to the frozen PostgreSQL namespace fixture and its paired evidence. Requirements: CORE-009, CORE-011, CORE-012, HUB-024; compare AGENTS.md, SECURITY.md and docs/phase0/execution/resume-02/plan.md. Broad initial discovery ended with F1/F2 below; subsequent work is correction verification and the explicitly added PostgreSQL scope. The parent subsequently added the sqlite-vec license supplement; its F3 correction is independently verified. No unreviewed candidate backlog remains in the requested files.

Discovery budget: eight minutes for the initial bounded artifact/cache scan; later work is corrective verification plus explicit PostgreSQL/license scope additions. No whole-repository test-value sweep was performed.

The explicit temporary file list replaces git-based discovery because these candidates are not repository-owned yet. Assertion markers exist in both initial test files. No suppressed tests, assertion-free test files, copied export inventories or duplicate-file retirement candidates were found. No Python COMMENT tokens or lint suppressions occur in the scoped implementation/test files. The pstack no-comments skill and its delegation reference were read; no comment target required an additional review. No separate Comment Sicko subagent ran, and no full no-comments workflow completion is claimed.

## Findings

### F1 — P2: missing required wheel structure could succeed — corrected and independently verified

Original inspect_python_artifacts.py:67-91 accepted missing RECORD and never checked WHEEL; collect/main gated only missing licenses (128-129,148). The positive fixture (test_inspect_python_artifacts.py:22-30) omitted both required members. Running its real CLI under `-I -B -O` returned exit0, status collected_unreviewed and record_validation missing. All nine original tests still passed. Frozen pre-fix hashes and literal result: `artifact-prefixed-snapshot.json`.

The owner added a valid WHEEL/complete RECORD positive fixture, required WHEEL/version/root/tag validation and required RECORD checks. The reviewer independently ran all 13 corrected CLI tests: 13 passed, 0 failures/errors. The valid control plus four added regressions against the retained pre-fix collector produced 4 assertion failures and 0 setup errors across 5 tests; the valid control passed. See `artifact-correction-results.json` and `artifact-{corrected,prefix-control}.log`.

Corrected collector SHA256: 0170e9c6ecffd04766042a5193e97f5c8528642fbd915bd968c880174c30f645. The real 71-wheel inventory independently reproduces byte-identically, SHA256 8313756af302a4c40aad8bafe29a5a769f50e95b0c3c0ef087ae63872cfb7cb7, exits2 only for sqlite-vec missing license evidence. All corrected handoff file hashes match. No production or legal approval follows.

### F2 — P2: trace invariant checks disappear with Python optimization — corrected and independently verified

Original cache/summarize_trace.py:28,30,35 used assert for disabled-cache mutation, positive control and internet endpoint checks. A synthetic trace with a disabled-cache openat and AF_INET connect exits1 normally but exits0 under `-I -B -O`, reporting one forbidden file operation and one internet endpoint. Frozen exact synthetic input/results: `cache-prefixed-findings.json`.

Related test gap: test_fixture_gates.py:41-56 used a wrong callsite in phase/address cases, so unrelated callsite rejection masks missing phase/address predicates. The classification/no-import assert checks at55-58 also disappear under-O. Main test_dspy_cache.py uses explicit check exceptions, so this does not negate the observed run-05 behavioral results. The owner replaced assert gates with explicit failures and added valid synthetic probe classification plus negatives changing one property each. Independent rerun: corrected trace CLI tests 16/16; preserved pre-fix 10/16, with six optimized forbidden cases falsely accepted. All 15 fixture gates pass under-O. Original run-05 trace passes corrected checker under-O with byte-identical summary. All 271 refreshed handoff hashes match. Owner mutation suite 20/20 is retained and reviewed, not independently rerun. Main fixture hash remains unchanged.

### F3 — P2: missing license entries still produce a recovered-license result — corrected and independently verified

The added standalone licenses/verify_sqlite_vec_license_evidence.py:33-38 validates only the source entries supplied by source-evidence.json; lines 61 and 65 then report source-license evidence recovered without requiring LICENSE-MIT or LICENSE-APACHE. Independent owned-directory control under-O: original inputs produce two verified licenses; omitting both license manifest entries and files still succeeds with zero source licenses and the recovered status. Distribution approval remains not_granted, but the claimed license evidence is absent. Exact results and original source hash6342410851ec270587266e873d10f16f003ec4d51e84519687ad7b0db059fce7 are in license-negative-control-results.json. No actual source/manifest file was modified. The owner now requires the exact five reviewed source identities, commit/tree, path, URL, Git blob, SHA-256 and byte counts. Corrected verifier SHA256 16cedac2440ed32e6094a16291ff40e5f3085a349825de890dcbc8897765f470. The reviewer independently ran all 12 CLI tests under-O: 12 pass. The same 12 tests against preserved pre-fix source produce six assertion failures, zero setup errors, with the valid positive control still passing. All final handoff hashes match. Evidence: license-correction-results.json and license-{corrected,prefix-control}.log.

Positive supplement inspection verifies the pinned wheel/release-manifest hash relationship, exact native payload equality, source Git-blob/SHA-256 correspondence and Python helper suffix; no upstream code or native extension was loaded. Signed publisher attestation, reproducible build, full native closure and notice/distribution approval remain explicitly unverified. A source license supplement cannot erase the wheel's missing embedded license result.

## Independent verification already completed

- Legacy artifact six-case control: positive passed; five negative assertions failed, 0 setup errors. Nine pre-fix tests passed. Corrected13 pass; four new regressions independently fail against pre-fix source.
- Wheel selector ran without `--fetch`:71 packages, 24,305,091 bytes; selected-wheels.json reproduced byte-identically. No network acquisition was repeated.
- Corrected real artifact inspector ran under-O: exit2 and sqlite-vec-only incomplete license evidence; output byte-identical. Embedded RECORD/metadata checks cover all 71 actual wheels.
- Frozen cache HANDOFF.json: all 28 file hashes/byte counts matched. run-05 fixture and source-manifest hashes match actual final sources. All 268 DSPy and 7 DiskCache Python file hashes match locked wheels; urllib3 scope checks exactly its IPv6-probe source file. This is not a complete installed-source verification.
- run-05 raw outcomes: default/late-disable each have 17 cache events and 32 SQLite events, then the intended cache_disabled_invariant failure. Four disabled LM cases and serializer have 0 cache/SQLite events. All include the denied exact urllib3 IPv6 probe; the guard raises before bind. Explicit positive/negative serializer controls are harmless in-memory effects.
- Local independent cache runner: default/late-disable/disabled-sync/concurrent-sync/serializer give expected outcomes; disabled-async and concurrent-async hit internal SIGALRM(-14). Runner exits1 and refuses to count those setup failures as behavioral success. `cache-independent/evidence.json` preserves all child evidence. Approved-context independent rerun subsequently exits 0 with all seven expected scenario outcomes, including both async cases. Separate results are in cache-independent-approved/evidence.json. The sandbox failures remain retained.
- PostgreSQL frozen evidence and every referenced artifact hash match. ASTs for NamespaceCases, operation, invalid_test and prefix_test match the original SQLite fixture exactly. All 9 adapter source files per old/fixed wheel independently match installed/extracted bytes and retained hashes.
- PostgreSQL original full matrix: 128 cases on each version; old 3.1.1 has 62 failures/0 errors/0 skipped; fixed 3.1.3 has 128 pass. Both versions pass sync/async positive controls. Independently repeated 6 selected cases/version under-O against the approved private socket: old 2 positive passes + 4 behavioral failures,0 errors; fixed 6 pass. Exact commands, sanitized environments, raw logs and summaries are in `postgres-red-independent.json` and `postgres-green-independent.json`.
- Both PRD source files have no working-tree diff. Independent `python3 -I -B scripts/verify_planning.py --self-test` exits 0: eight negative cases rejected, 170 requirements and 42 tasks validated. Final integration belongs to the lead.

## Test-value verdicts

No retirement or deletion is recommended. Candidate count 0; production LOC removed 0; test LOC removed 0. Existing same-boundary cases should be extended for newly found regressions.

- Retain artifact CLI tests: they independently protect exact digest/identity, license-incomplete states, archive membership and required wheel structure. Failure modes are credible ingestion mistakes; CLI boundary needs no production-only seam. Green proves synthetic/retained wheel inspection only, not legal approval, publisher authenticity or complete SBOM closure.
- Retain cache public sync/async/concurrent scenarios and enabled controls: they protect disabled response-cache behavior through real upstream code with explicit LM cache lookup enabled. Default/late-disable controls prevent universal-denial false greens. Engines are in-memory; this is no provider acceptance, authorization or OS sandbox proof.
- Retain serializer controls at the actual restricted-loader boundary: primitives and explicit trusted hooks provide live controls for rejecting untrusted callable/state hooks. They do not qualify every allowed class or file-backed serialization path.
- Retain PostgreSQL public matrix: real storage snapshots and successful valid operations protect observable namespace matching and rejected batch atomicity. Sync/async paths are distinct public surfaces. No production seam was added; no RLS, pool/concurrency or cross-tenant authorization claim follows.

Suppressed-tests appendix: none. Retirement cards/history/caller counts: not applicable because no candidate was proposed for deletion; temporary candidates have no git history.

## Remaining limits

SQLite-vec wheel notice/distribution decision, native/vendored license/advisory closure, DiskCache advisory, full source/SBOM closure, pool/index/resource authorization, hostile cache tampering, runtime/OS containment, recursion, reference benchmarks and full requirement acceptance remain open. Fresh process/time/memory/file/descriptor limits bound these synthetic runs; they do not define or qualify a deployment policy. No approved requirement or security control changed during this review.

## Final repository integration review

All 404 integration-map entries independently match both original temporary bytes and repository stored hashes/lengths; gzip decompression restores the exact 11,157,201-byte trace. Both PRDs, SECURITY.md and tasks/dependencies.yaml are byte-identical to HEAD. Requirement records only acquire continuation links under existing partial_evidence; no acceptance is promoted. Backlog, status, dependency manifest and traceability consistently leave RG-P0-DEPS incomplete and the implementation gate closed. The architecture edit corrects the stale assertion that no experimental lock exists; it does not approve a production lock.

Reviewed retained root regression logs: SQLite 128 pass; MCP resource-validation off has exactly three behavioral failures and on has nine successful subcases with valid before/after dispatch controls. These were inspected, not rerun by this reviewer. The server stop record exits0 with no socket/PID file; the reviewer finished database work before shutdown.

The initial integrated license supplement guide omitted the temporary sibling wheel layout required by its frozen script. The lead corrected evaluation/dependencies/RESUME-02.md:37-47 with explicit new temporary licenses/ and artifacts/wheels/ staging and invocation; source bytes remain unchanged. Those paths match the verified fixture layout. No additional runtime test was required for this documentation-only correction. The independent-review/ directory link is intentionally pending the lead's copy of this frozen handoff. No other missing link was found in the top-level continuation report, status, reproduction guide or traceability ledger.

Final `python3 -I -B scripts/verify_planning.py --self-test` exits0 after integration: all eight negative controls rejected, 170 requirements/42 tasks validated. `git diff --check` exits0. The lead owns final handoff-manifest generation and secret-scan triage; this report does not claim those later checks or a clean overall security scan. No remaining source/test edit is requested from this audit.
