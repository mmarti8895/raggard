Final disposition: both findings resolved. This record is chronological; the final re-review section supersedes initial checkpoint status and hashes.

# Independent Phase 0 execution review

Status: DONE — independent review complete; IR-01 and IR-02 resolved on final re-review. Phase 0 qualification remains incomplete and blocked. The initial checkpoint below is preserved as history; final disposition is at the end.
Task: RG-P0-DEPS independent verification. Requirements: CORE-009, CORE-011, CORE-012, HUB-024; SECURITY.md; AGENTS.md quality/evidence gates. Dependencies: architecture approval and retained dependency experiments. Scope: two evaluation/dependencies test modules, their red/green evidence, dependency/security/platform research, approval and task-state records. Non-goals: implementation, installs, network, service startup, production qualification, dependency adoption. Acceptance: independently assess assertions/evidence and report actionable defects without repository edits.

Applied installed gstack-test-audit SKILL.md and shared preamble 4ec4c1605bc7 in report-only mode. Read installed pstack show-me-your-work and no-comments guidance to review decision-trail/comment intent; no competing implementation workflow was started. Explicit lead scope overrides global skill-start/end logging, dashboard writes, external models and nested agents. This checkpoint earns no saved dashboard credit. Two test files reviewed; bounded discovery completed within eight minutes. No repository file was edited. No candidate deletion applied; production/test LOC changed: 0/0.

## Findings

### IR-01 — P2: Repository reproduction instructions depend on unretained temporary scripts

Evidence: docs/phase0/dependency-results/mcp-tests/README.md:9-10 directs readers to /tmp/raggard-execution/mcp-tests/run_case.py. That driver is absent from repository file inventory. MCP evidence.json points to /tmp/.../test_audience.py; store-tests/evidence.json:28-29 points to /tmp/.../test_sqlite_namespace.py. Retained repository tests exist with matching recorded digests, and hash-bearing environment locks exist, but there is no durable recipe joining them into the claimed sanitized red/green runs. A fresh checkout cannot run the documented commands after temporary state is removed.

Fix: retain a repository reproduction guide or small driver that provisions explicitly separate hash-locked environments and invokes evaluation/dependencies/test_mcp_audience.py and test_sqlite_namespace.py from the checkout, with finite timeout and sanitized environment. Record original commands as historical evidence; do not rewrite history to imply new commands produced old logs. Preserve the documented async sandbox limitation and distinguish expected red exit 1 from setup failures. Acceptance: a reviewer can reconstruct runs using only retained artifacts and standard tools; no dependency adoption is implied.

### IR-02 — P3: Duplicate error-message golden asserts upstream prose without a declared contract

Evidence: evaluation/dependencies/test_sqlite_namespace.py:104-111 duplicates dotted batch GetOp rejection, already exercised by generated test_reject_dotted_batch_get via invalid_case:62-84. The extra assertion compares the entire English exception sentence. The retained namespace advisory and installed validate_op_namespace public docstring promise InvalidNamespaceError, not byte-exact prose. Repository contract search found no requirement for this sentence. A harmless upstream wording change fails qualification despite preserved rejection, zero data return and unchanged store state.

Fix: remove this duplicate case or remove exact prose equality and retain only a genuinely distinct required diagnostic contract. Do not remove the existing behavioral rejection/mutation checks. Retirement card: test=test_dotted_batch_error_contract; detects=upstream sentence changes plus duplicate dotted read rejection; non_test_callers=none found by repository rg (these are untracked files, so git grep is insufficient); search_command=rg -n 'test_dotted_batch_error_contract|Namespace labels cannot contain periods|InvalidNamespaceError' evaluation docs/contracts SECURITY.md; stronger_proof=generated dotted batch get case verifies exception class, no result and unchanged snapshot; history=git log --follow for file returned no history (untracked); unlocks=no production code; validation=run both fixed and vulnerable suites, expect preserved red/green distinction. Verdict=rewrite/retire duplicate; proposed full-method removal is 8 test source lines, 0 production lines, but no edit authorized/performed by reviewer.

## Retained tests and value

SQLite: retain sync/async, direct/batch, mixed-batch atomicity and prefix/suffix/wildcard cases. They call the actual public store against real in-memory SQLite. Value: protects=namespace encoding and rejection before mutation; fails_when=validation or escaping regresses; why_new=direct and batch APIs and sync/async implementations can diverge; seam=none; no_claim=Raggard authorization, Postgres or production persistence.

MCP: retain real ASGI request plus registered tool dispatch accounting and successful controls before/after denial. Value: protects=configured intended-resource checking before tool execution; fails_when=resource validation is disabled or bypassed; why_new=status alone cannot prove denied requests did not dispatch; seam=none; no_claim=JWT signature/issuer verification or tenant policy (synthetic verifier).

No assertion-free/source-grep/export-list tests or suppression markers found in either module. Dynamic table generation is justified by public API and sync/async matrix, rather than gratuitous test-only production seams. The MCP audit hook is process-global at import; keep these qualification scripts explicitly standalone if later adding test discovery, or move hook activation to a standalone child runner before importing SDK code. This is an integration caution, not a current production defect.

## Independent verification actually executed

All commands from repository root, using supplied installed environments; no installs or network:

- env -i PATH=/usr/bin:/bin timeout 15 /tmp/raggard-execution/lead/mcp-venv/bin/python -I -B evaluation/dependencies/test_mcp_audience.py --validate-resource on — exit 0; all nine subcases pass; correct resource dispatches once before and after denials.
- Same command with --validate-resource off — exit 1; precisely three assertion failures for wrong/missing/wrong-path resources; each returned 200 and dispatched once. Other six controls pass.
- env -i PATH=/usr/bin:/bin timeout 15 /tmp/raggard-execution/lead/store-fixed-venv/bin/python -I -B evaluation/dependencies/test_sqlite_namespace.py SyncNamespaceTests — exit 0; 64 tests, 0 failures.
- Same store command with store-vulnerable-venv — exit 1; 64 tests, 31 assertion failures. These are behavioral assertion failures, not import/fixture failures.

Retained full SQLite logs report 128 unique tests with 62 failures on 3.1.1 and 0 on 3.1.2. This reviewer did not rerun async cases because the already-demonstrated sandbox thread interference would add no useful independent result. Full-log hashes independently match evidence.json. Source hashes match: MCP 9e71d440272e3ede30851ea1086a079000b3e3e2ce0a05373c5562920d88cc89; SQLite b1d233561719734e43f945041e29dda3ba3daddae2439ff443df81679e4b791d. The MCP retained red/green log hashes also match. Import/fixture failures and duplicate-discovery logs are correctly separated from final behavioral results.

These are upstream-version/configuration regression controls, not a claim that a repository production implementation failed then was repaired. Git base control is unavailable: repository files are untracked and there is no production implementation change. Expected-red failures are evidence, not remaining product defects.

## Security, approval and traceability assessment

Approval record snapshot digest matches retained artifact-manifest.json. Its interpretation confines approval to architecture/evaluation and explicitly preserves RG-GATE-IMPLEMENT. Backlog correctly leaves RG-P0-DEPS in_progress and platform/runtime/implementation blocked. No approval waiver or evidence of unsafe production enablement found in reviewed changes. No access to the lead's full user-turn transcript was provided, so this reviewer cannot independently authenticate the quoted owner instruction; approval assessment covers internal consistency and stated scope only.

The platform report correctly distinguishes host/resource prerequisites from measured candidate failures and does not award superiority or benchmark scores. DSPy source/wheel comparison is expressly weaker than publisher attestation. DiskCache, transitive licenses, Graphiti, Postgres, provider mediation, JWT/issuer and production tenant checks remain unresolved. Missing tests for these gates must remain blockers, not be inferred from the two narrow suites. Do not promote the security research snapshots' earlier statuses without reading later addenda.

At this checkpoint docs/phase0/decisions.tsv ends at execution_resume (line 17). The lead is actively consolidating records; append exact-pin correction, cache vulnerability, harness corrections, final experiments and review resolutions before handoff. This is pending consolidation rather than a final stale-trail finding.

## Follow-up

Re-review the lead's consolidated report, durable reproduction recipe, decision trail, task states and finding dispositions. No unreviewed production or dependency-security acceptance should be inferred from passing these suites. Attention: an independent review did run; flags IR-01 and IR-02 above remain open at this checkpoint. Transcript authentication and independent async rerun are explicit limits.


## Final re-review and closure

Reviewed the consolidated tasks/STATUS.md, dependency-results/REPORT.md, eval/manifests/dependencies.json, RG-P0-DEPS backlog evidence/blockers, docs/traceability/execution-evidence.md and updated decisions.tsv. Also inspected maintenance-review.md and cache-review.md, the deferred cache fixture, readiness-checks.json and the revised reproduction guide/tests.

- IR-01 RESOLVED: evaluation/dependencies/README.md now gives independent temporary environment creation, hash-required binary-only lock installation and repository test paths. All four red/green commands have finite 45-second timeouts and sanitized environments. Expected red exit status is distinguished from import/timeout/fixture failure. Original temporary paths remain correctly labeled historical evidence. No installation was performed by this reviewer; reproduction instructions were inspected rather than fresh-installed.
- IR-02 RESOLVED: the full exception-prose equality is removed. The renamed dotted batch case retains InvalidNamespaceError and victim preservation. Its small overlap with the broader generated matrix is optional simplification, not an open defect. The source was rerun by the lead for full128 cases on both adapter versions, preserving62 red failures and0 green failures. This reviewer independently reran both sync64-case controls after the edit: fixed exit0 with0 failures; old exit1 with31 assertion failures.
- Revised SQLite source digest a3c3e20fbf31a228ae548e5ef56c62cbdaff1e085964371473d7e6fd0faa55e4 matches evidence.json. Refreshed full red/green logs independently match their declared SHA256 hashes and contain128 tests/62 failures versus128 tests/OK respectively. Async rerun remains lead evidence, not a new reviewer execution claim.
- Executed python3 -B scripts/verify_planning.py --self-test: exit0; all8 mutations rejected,170 requirements and42 tasks passed structural checks. The output explicitly excludes product and empirical gate execution. This supports structural traceability, not dependency acceptance.
- Independently counted71 OSV query entries and71 response entries; only DiskCache has findings. Both advisory records cross-reference the same CVE and each other, supporting the one-advisory/two-alias description.
- Independently checked all53 retained maintenance source files against maintenance-evidence.json:0 mismatches. This proves retained byte relationships, not independent live re-retrieval or a representative maintainer-response study. The report expressly states those sampling limits. No new runtime fix is credited from issue closure/source inspection.
- readiness-checks.json retains the two uv pip check successful outputs and Compose version output. Docker selected fields are explicitly labeled filtered, avoiding a false raw-output claim. Reported16034983936 bytes equals about14.93GiB and cannot satisfy the approved32GiB reference machine.
- The exact-wheel cache review/fixture is explicitly deferred, syntax-only and uncredited as behavioral evidence. Its private-function tests are not presented as startup, public FanoutCache, tenant or filesystem qualification. The required public import/configure/first-use and real-cache checks remain open.
- The manifest says partial_unqualified; backlog and status keep dependency/platform/runtime/production gates closed. The traceability ledger explicitly leaves product acceptance specified_not_implemented. Decision trail now records pin corrections, harness changes, paired controls, findings/resolutions, maintenance and stopping scope.

No new blocking defect found in this bounded final evidence review. The documented external inputs are genuine prerequisites for full host/model/assets/benchmark qualification. They do not imply all other engineerable work is exhausted: status and backlog explicitly retain cache/PostgreSQL/native/transitive/SBOM and runtime tasks. The handoff must remain partial/blocked, without claiming implementation completion, full dependency approval, benchmark success or security-waiver acceptance.

Attention: independent review actually ran. IR-01 and IR-02 are resolved. Remaining product/security gaps are stated gates rather than suppressed findings. Review limitations remain: no fresh installs, no independent async rerun, no live upstream re-retrieval, no complete transcript authentication, no production runtime validation. Repository edits by reviewer:0. Saved dashboard credit:0.
