PR type: application

# Pre-Landing Review: No issues found in the final reviewed source

Status: DONE_WITH_CONCERNS — no unresolved observable code defects in this bounded evaluation scope. Live provider qualification and outside-model review remain unverified. This report does not close a product requirement or production security/dependency/budget gate.

Reviewed task: RG-P0-OAUTH-04; requirement references FR-10, CORE-015, CORE-016, CORE-017; parent tasks RG-P0-DEPS and RG-P0-RUNTIME. Scope is the new temporary evaluator and memory guard, with absent evaluator as base. It is not a review of unrelated repository changes. Lead owns final repository integration; reviewer changed only `/tmp/raggard-oauth-04/review/`.

## Final source and review basis

| File | SHA-256 |
|---|---|
| `implementation/oauth_eval.py` | `647934861e8552a0380962c7e04a07563edfd3cbb551232326fd0f8d044cf076` |
| `platform/memory_guard.py` | `6db69ea721fed655ab38b7ddd803006a6a9847964fc2776ab7ef02bbbd5c38a2` |
| `implementation/tests/test_oauth_eval.py` | `61521610eecd4ea17f89ca4f5e23f5d373bbda14784b7970540763c61eff1bcf` |
| `platform/test_memory_guard.py` | `a12aa0de0b642645ac4d7c9455d3cace98633236d3b16e4e83bc837f0183076f` |

The exact copies and hash manifest are in `verified/`. Live implementation hashes matched after the independent final test run. Installed gstack review skill was applied with full applicable shared preamble, plan-completion, checklist, blocker calibration and native adversarial sections. Read-only stop rule applied; no reviewer fixes were made. The installed review-army section is empty. Installed gstack test-audit value/retention criteria were applied to these new tests only; see `test-value-audit.md` and JSON sidecar.

Read `AGENTS.md`, `SECURITY.md`, `docs/phase0/execution/oauth-04/plan.md`, prior independent design review and selected candidate-B design. Full initial source/test content and each subsequent changed-source/test delta were read by the checklist reviewer. Native adversarial reviewer read the full non-fixture source on each final repair pass; its fixture review intentionally remained summary-only. Actual installed PyJWT code was inspected for local RSA JWK construction, verified-decode defaults, and issuer/audience/time claim checks.

Scope Check: CLEAN for the supplied bounded tooling. No unrelated behavior expansion found. Static plan deliverables exist: one operation, fixed synthetic prompt, returned model selection, protected stable registration, single-use OAuth state/nonce/PKCE, verified identity/grants, fixed destinations, admission audit, bounded transport/cleanup and credential-free supervision. No product requirement is marked complete. Commits/rebase/publication are explicitly excluded by the bound plan. No fetch, push, deployment, package installation or framework upgrade was performed.

## Findings resolved before this result

1. **Absolute header deadline:** earlier `conn.getresponse()` could read slow headers beyond the total network/stream deadline. Real local parser reproduction took 0.499 seconds against a 0.1-second cap. Scoped POSIX alarm now covers connection/request/headers/body; the credential-free parent also enforces per-operation deadlines for blocking native/DNS calls. Final independent probe: immediate headers pass in 0.031 seconds; slow headers stop at 0.100 seconds for the same 0.1-second cap.
2. **Incorrect inference counts:** earlier predispatch expiry reported one inference request despite zero connections/request calls. Reservations, completed request writes and uncertain writes are now separate. Independent expired control gives 0 connections, 0 request calls, 0 inference requests and 1 attempt; positive gives 1 completed request. Completed write is not represented as proof of provider receipt or execution.
3. **Supervisor completion race:** the first deadline repair checked a stale timeout before a queued finish frame/exited child, producing success then contradictory timeout/exit 1 after parent scheduling delay. Final supervisor reaps completed child and drains bounded frames before timeout classification. Positive and injected-delay controls now both return 0; the new regression also covers a worker continuing non-network work after the finish frame. No timeout or grace was increased.

Earlier draft numeric-token-type handling, callback recursion, denial descriptions, client-ID assumptions, cleanup deadline and admission outcome were also observed corrected before final review. Historical findings/probes remain in `review-cycle-1.md`, `review-cycle-2.md`, native reports and precision-gate outputs. Both sets of blocking findings passed `gstack-review-precision gate` with exact quotes, source anchors, reachable triggers and checked callers. Final open finding count is zero.

Gate edits: none — report-only review; no approved requirements/security controls or tests were weakened. Synthetic registry test fixtures moved to private default temporary storage because group-writable repository ancestors are correctly denied. Unsafe-permission tests remain; fixture placement is not a guard relaxation. The reviewer's initial copied directory mode caused a similarly documented setup failure and was corrected only within reviewer-owned files.

## Actual independent verification

Interpreter: `/tmp/raggard-resume-02/candidate-venv/bin/python`. No live OAuth, existing credentials, browser login or provider inference was exercised; paid provider spend was $0.

| Command / artifact | Actual result |
|---|---|
| `-I -B -m unittest discover -s /tmp/raggard-oauth-04/review/verified/tests -p 'test_*.py' -v` | Exit 0; 41 tests passed in 10.151 seconds; `verified-tests.log` |
| `-I -B /tmp/raggard-oauth-04/review/repaired/test_memory_guard.py` | Exit 0; unchanged final guard/tests, 7 tests passed in 1.132 seconds; `repaired-memory-tests.log` |
| `-I -B /tmp/raggard-oauth-04/review/verified-integrated-memory-probe.py` | Exit 0; complete final evaluator import plus real guard: core limits `[0,0]`, dumpable 0, locked memory 60868 KiB; JSON artifact alongside probe |
| `-I -B /tmp/raggard-oauth-04/review/repaired-count-probe.py` | Exit 0; expired and valid send controls match actual calls; `repaired-count-probe.json` |
| Native final header and watchdog probes | Exit 0 for each; final source paths/hashes, commands and outputs in `adversarial/verified-report.md` and its linked artifacts |

Earlier independent runs are retained, not fabricated as passing: initial copied-directory setup failure; draft 30-test run with one token-type assertion failure; first ready 33 tests passed; first repaired 40 tests passed. The three review-discovered defects were reproduced before being closed. These are behavioral regressions against the supplied earlier snapshots; a repository baseline control is unavailable because the evaluator is new.

Coverage includes callback substitution/replay/expiry/exact path and Host; signed identity positive and wrong signature/key/header/claim rejection; grant rejection before catalog; returning identity preservation; filesystem permissions/symlink/locking; fixed endpoint/TLS configuration and redirect denial; audit failure before inference; SSE fragmentation, errors, duplicate terminal/truncation/output/usage rejection; zero retries/second-call denial/API-key non-use; redacted canary evidence; cleanup/cancellation; real subprocess whole/per-network deadlines; real kernel dump and current/future memory lock controls. TLS tests prove configured policy and destinations, not live public TLS. Synthetic protocol fixtures do not establish provider acceptance.

The test-value audit retains all 48 tests, with zero retirement candidates and zero source/test LOC removed. New deadline tests protect an explicit deadline contract, not a performance target. New JWT cases extend an existing table. No test-only production export, wrapper or configurable bypass was added. All tests retain meaningful assertions and negative cases have positive controls at the owning boundary.

## Public CLI and evidence contract

- Default invocation prints offline help and exits 0. `smoke --authorize-only` performs guarded fresh authorization, identity/grant validation, catalog and cleanup, with zero inference requests.
- `smoke` without explicit plan-only confirmation exits 1 before OAuth. Even with that flag, a new unverified registration is denied; a prior authorize-only verified registration is required. The flag is a trusted operator attestation after inspecting the specific app's provider settings, never inferred from generic $0 authorization.
- Optional later inference uses one fixed synthetic prompt, one returned model, `store:false`, `stream:true`, no tools/retries/refresh/API keys. Provider output cap remains explicitly deferred.
- Live CLI forks before credentials. Child clears environment, sets owner-only umask, changes working directory and enables memory controls before OAuth. No post-guard fork/exec path exists. Main-thread POSIX deadlines are required; direct unsupervised imports do not supply the hard native/DNS watchdog.
- Parent IPC carries only fixed three-byte start/finish plus allowlisted endpoint index, at most 12 frames. It contains no state, URLs, codes or credentials. Hard termination reports cleanup unconfirmed and request completion unknown.
- Receipts include task/run/phase/outcome, cleanup, attempted/completed/uncertain write counts, per-endpoint HTTP status, elapsed time, document/profile/input hashes, model slug/hash, usage and deferred/billing labels. `inference_requests` is completed client request writes. No provider receipt/execution claim follows from that field alone.
- Admission is fsynced before inference; write failure prevents the POST. Registration contains only host/client/issuer/label and pseudonymous identity digest. Refresh revocation is attempted once with fresh bounded cleanup; failed or indeterminate exchange/cleanup is unconfirmed. Token bytes are excluded from receipts/files/logs. Fresh authorization URLs are intentionally shown only for same-host browser handoff and must not be copied into persisted evidence.

## Remaining limits and next step

No code blocker remains for the reviewed bounded authorize-only handoff. External-state checks remain unverified: actual same-host browser callback, provider JWKS and account eligibility/grants/catalog, app-specific allowance-only and disabled paid-credit spillover, and any inference/usage. The lead has restricted the first live run to authorize-only; actual billing/consent evidence is still required before inference. `billing_verified:false` and `paid_cost:unknown` correctly preserve that distinction. Only provider `max_output_tokens` testing was deferred by the owner.

Python cannot promise immutable-string erasure; privileged host access and future hibernation changes remain documented residual risks. This single-user evaluator does not establish production tenant/node isolation, transactional audit or RLM/budget/security qualification. No new dependency was introduced by this review and no dependency gate was closed.

Adversarial review synthesis: checklist review complete; native Codex pass complete and clean on final hash (same harness, no independent-model claim); external Claude Code adversarial/structured coverage missing under explicit native-only/$0 owner restrictions. This is recorded separately and not credited as completed. No external provider process was started.

Lead subsequently integrated the evaluator, guard and evaluator tests under `evaluation/oauth/`; reviewer verified byte-for-byte equality to final reviewed snapshots. Recommended next task: preserve repository-owned task/evidence records and perform the authorized manual same-host authorize-only handoff. Preserve live blockers and redacted outcomes; do not promote synthetic results to live-provider or product completion.

## Independent post-integration secret-scan triage

Lead reported a new-document scan exit1 with two generic-api-key matches, and requested independent verification. Reviewer read the bounded triage record and checked `docs/phase0/execution/oauth-04/implementation/task.json:59` and `:61` directly against SHA-256 digests recomputed from integrated `evaluation/oauth/oauth_eval.py` and `evaluation/oauth/tests/test_oauth_eval.py`. Each line contains exactly one digest and matches the actual file. Both are nonsecret artifact-digest false positives; no scanner rule was suppressed. Independent evidence is `independent-secret-triage.json`, which omits candidate values. This verifies those two candidates only; the lead's scanner execution is not represented as an independently rerun scan.
