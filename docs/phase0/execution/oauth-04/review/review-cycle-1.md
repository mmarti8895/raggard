PR type: application

# Pre-Landing Review — RG-P0-OAUTH-04

Status: draft findings returned for repair; no live authorization approval or product qualification.

Scope: the bounded new `/tmp/raggard-oauth-04/implementation/oauth_eval.py` and `/tmp/raggard-oauth-04/platform/memory_guard.py`, plus their tests. Base is absent evaluator, not the unrelated repository branch diff. Lead owns integration; reviewer changed only `/tmp/raggard-oauth-04/review/`. Parent supplies requirement binding: FR-10, CORE-015, CORE-016, CORE-017; RG-P0-DEPS/RG-P0-RUNTIME remain open. Paid provider spend was $0; no credentials, browser login, existing credential stores or live provider calls were used.

Installed `/home/mars/.codex/skills/gstack-review/SKILL.md` applied with its full shared preamble, plan-completion, checklist, blocker calibration and native adversarial sections. Read-only stop rule applied; interactive fix-first sections did not apply. The empty installed review-army section added no specialists. No remote fetch/push or global configuration changes occurred. Explicit owner restrictions suppressed external Claude Code adversarial and structured passes; this is missing outside-model coverage, not completed coverage.

## Source snapshots and scope audit

- Draft source: `snapshot/oauth_eval.py`, SHA-256 `b789c2f6c4cbb4953b18bfa24a49323e62e44cefb000725cd3e334c5704a92b1`.
- First ready source: `final/oauth_eval.py`, SHA-256 `33aec0517642e63cc23354a4a346b582eefac1b66fd381399f8089fb39c9462d`.
- Memory guard: SHA-256 `6db69ea721fed655ab38b7ddd803006a6a9847964fc2776ab7ef02bbbd5c38a2`.
- Test hashes are captured in both snapshot directories' `SHA256SUMS`.

Scope Check: REQUIREMENTS MISSING for the two verified defects below; no unrelated scope expansion observed. Full source and test content read by checklist reviewer; full initial source plus complete changed-source delta read. The native adversarial reviewer read non-fixture source fully and tests in summary mode only (test names/counts), an explicit reduced fixture review.

Plan binding: `/home/mars/Desktop/projects/raggard/docs/phase0/execution/oauth-04/plan.md`, conditions in `oauth-03/independent-design-review.md` and selected `candidate-b/design.md`.

Static deliverables audited: one public bounded operation, fixed prompt and returned catalog model, separate memory guard before credentials, stable protected registration, state/nonce/PKCE callback, verified JWT and token grants, fixed destinations/no redirects, admission/outcome records, bounded cleanup, synthetic tests, independent review. These exist, subject to behavioral defects below. No production requirements are marked complete. Earlier/future workflow tasks (two retained designs, lead integration and task persistence) remain lead-owned. Commits/rebase/PR publication are explicitly excluded by plan.

External-state checks remain UNVERIFIABLE here: fresh same-host provider callback, trusted provider JWKS, actual account eligibility/grants/model availability, app-specific allowance-only/no-credit settings, provider inference and usage. The owner deferred provider `max_output_tokens` only. No synthetic check establishes those live facts.

## Pre-Landing Review: 2 issues (2 critical, 0 informational)

1. [CRITICAL] (confidence: 10/10, blocking: yes) `final/oauth_eval.py:329` (also 308, 353, 799, 864): `response = conn.getresponse()` parses response headers before the absolute-deadline check. A peer sending timely individual header lines retains the credential process beyond the stated network/stream deadline. Native local loopback probe uses the real stdlib header parser, no TLS/provider claim: 0.1-second deadline, fast positive 0.019 seconds, slow path 0.499 seconds. The 750-second supervisor eventually bounds the worker, but does not enforce the specified 15/60-second per-request bounds. Fix: one absolute request/header/body deadline, preserving supervisor fallback for blocking system calls.
2. [CRITICAL] (confidence: 10/10, blocking: yes) `final/oauth_eval.py:307` (also 309, 799, 840): `self.counts[endpoint] += 1` executes before deadline validation, connection creation or request. Public `inference_requests` repeats this reservation count. An expired overall deadline produces zero connections and zero request calls but reports one inference request. Positive control produces one connection/request/count. Fix: retain one-shot reservations separately and report send-boundary dispatch accurately, including any explicitly indeterminate partial-send cases.

Both exact quotes and caller guards were re-read. `gstack-review-precision gate --repo /tmp/raggard-oauth-04/review/final --read-only --format text` accepted both blockers; output `precision-gate.txt`, input `findings.jsonl`. Report-only: no code fix was applied by reviewer.

Gate edits: none — read-only review; no requirements, approved security controls or existing tests relaxed. The temporary copy initially inherited group-writable review-directory permissions, so the registry guard correctly rejected all flows. Reviewer corrected only its own snapshot directory modes to 0700, without changing source/tests; this was a test harness correction, not a product gate change.

## Actual verification

Locked interpreter: `/tmp/raggard-resume-02/candidate-venv/bin/python`.

- `-I -B -m unittest discover -s /tmp/raggard-oauth-04/review/snapshot/tests -p 'test_*.py' -v`: initial harness run exit 1, 30 tests, 42 assertion failures/1 error due group-writable reviewer directories (`draft-tests.log`). Corrected harness run exit 1, 30 tests/10.209 seconds, one failure: numeric token_type yielded internal_failure rather than token_rejected (`draft-tests-secure-directory.log`). This source issue was fixed in the ready snapshot.
- `-I -B -m unittest discover -s /tmp/raggard-oauth-04/review/final/tests -p 'test_*.py' -v`: exit 0, 33 tests/11.287 seconds (`final-tests.log`).
- `-I -B /tmp/raggard-oauth-04/review/snapshot/test_memory_guard.py`: exit 0, 7 tests/1.556 seconds (`memory-tests.log`). Real kernel child tests establish core limits, dumpability, and locked present/future memory on this host; negative cases deny before credential step.
- `-I -B /tmp/raggard-oauth-04/review/count-probe.py`: exit 0, expired and positive controls (`count-probe.json`).
- Native adversarial `-I -B review/adversarial/probe.py review/final/oauth_eval.py`: exit 0, real-parser header controls and callback-loop check (`adversarial/final-probe.json`). Draft mutual callback recursion no longer exists after iterative wait fix.

The checklist reviewer checked installed PyJWT's actual `RSAAlgorithm.from_jwk`, verified decode defaults and claim validation: RSA public construction is local, with no JWK network client, pinned RS256/issuer/audience/required claims and the client's own strict JSON/type/nonce/azp checks. No dependency was introduced or upgraded by this review.

Covered behavior: callback wrong/missing/duplicate state, path/Host/method/body changes, matched denial, expiry/replay/client substitution; signed identity positive and issuer/audience/azp/nonce/subject/time/key/signature/duplicate rejection; mandatory token grants; returning identity preservation; symlink/permission/lock denial; fixed endpoints/TLS options/redirect denial; admission failure before inference; SSE fragmentation/terminal/errors/usage/limits; no retry/second dispatch/API-key fallback; redacted canary evidence; cancellation/revocation and supervisor termination. Transport fixture tests verify configured destinations and TLS policy, not real public TLS. No claim of complete all-input security testing.

## Public CLI and evidence contract

Default invocation prints offline help and exits 0. `smoke --authorize-only` runs the child guard, browser handoff, identity/grants/catalog and cleanup with zero model inference. `smoke` without billing confirmation prints billing_confirmation_required and exits 1. Optional inference uses the fixed synthetic prompt, `store:false`, `stream:true`, one selected returned model, no tools/retries/refresh/API keys; provider output cap remains deferred.

The live CLI forks before credentials, clears the child environment, changes working directory and sets owner-only umask; the credential child enables memory protection and has no post-guard fork/exec path. Only a fresh authorization URL is intentionally shown for manual same-host browser handoff; it must not be copied into persisted evidence. Token/callback/raw response data is excluded from receipt output. The first live run is restricted by lead to authorize-only. `confirm_plan_only` is trusted operator attestation, never inferred from generic $0 authorization; actual app-specific settings must be inspected before any later smoke run. `billing_verified:false` and `paid_cost:unknown` correctly distinguish this from authoritative billing measurement.

Receipts include task/run/phase/outcome, cleanup status, counts, last HTTP status, source-doc/profile/input hashes, selected model slug/hash, usage, billing attestation and deferred cap. Registration files contain host/client/issuer/label and pseudonymous identity digest only. Admission is fsynced before the response POST; audit failure denies that POST. Cleanup confirmation means successful empty-body refresh-token revocation response, not guaranteed erasure; failure stays unconfirmed with a settings link. Python immutable-string erasure, privileged host access and future hibernation changes remain documented residual risks.

## Adversarial review synthesis

Checklist review: complete for supplied scope. Codex native adversarial: complete, same harness/model independence not claimed. Claude Code: missing coverage under explicit owner restrictions.

High confidence shared issue: header deadline bypass. Unique checklist issue: predispatch requests counted as inference. Native draft recursion was closed by observed final delta. Billing flag concern was dropped after confirming trusted operator boundary and required external app-settings verification; no untrusted caller path was invented.

Recommended next task: repair both defects, re-run focused real-parser/count controls and regression suite, then re-review final delta before authorize-only handoff. Live inference remains blocked pending actual billing/consent evidence. No product requirement or production gate is certified by this review.
