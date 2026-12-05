# Pre-Landing Review

PR type: application.

Pre-Landing Review: **No issues found.**

Task: `RG-P0-OAUTH-ISSUER-05-GSTACK`. Requirement references: FR-10, CORE-015, CORE-016, CORE-017 and the approved scoped issuer contract. Dependencies: reviewed diagnostics baseline and issuer contract. Scope: issuer parser delta, guard preservation, diagnostic dataflow, synthetic behavior, fresh adversarial review and test value. Non-goals: source/main edits, real callback inspection, browser state, credentials, provider/model calls, live OAuth or billing authorization.

Frozen source SHA256: `191a40e1ae58a4e7596cfdc54e40ec048bf4b4ab45d77f22b6472d78945dbada`.

Frozen test SHA256: `04d7f04316e70b8a59547ff92eb1b5f57aec746fa481788d5c251ac650d019b5`.

Gate edits: **none: read-only review; six additive tests and one extended CLI test retain the existing assertions. No test removal, suppression, weakened threshold or production-guard relaxation was found.** Source/test edits by reviewer: none. No new dependency or license decision.

## Scope and plan completion

Scope Check: CLEAN. The full source, test and README diff was read against `/home/mars/Desktop/projects/raggard/evaluation/oauth`, baseline source `fefdfec553fffdcc7431be29679d410de37a6a30dae2db4e93f20c7bc72c72d1`. The candidate directory is a supplied snapshot, not a Git branch; comparison used that explicit base, without remote fetch or PR/bot review. Immutable review copies are under `base/` and `candidate/`.

Bound intent: primary `docs/phase0/execution/resume-05/oauth-issuer-contract.md` and candidate `docs/phase0/execution/resume-05/oauth-issuer/plan.md`. The contract hash independently matches `ac2fd72eee4b890093a1c1a315103ca558baf06c1ee864503cbe02282ceab5b0`, which the new separate receipt reference records. Historical design/review references are unchanged.

All scoped implementation/verification items are complete: optional exact issuer, absent compatibility, matched denial, malformed/mismatched/duplicate/unknown rejection, state/replay/expiry preservation, zero rejected-input exchange, fixed diagnostics, existing regressions and independent review. Lead integration remains with the parent. There are no undeclared behavior changes; accepting the exact known `iss` field is the expressly approved change. No live retry or broader unknown-parameter acceptance is included in this review.

## Security review

- `_Attempt.parse:533–544` decodes the query once with existing strict parsing, field count and UTF-8 rules; rejects duplicates before building on the known-field allowlist; recognizes only the new `iss` field; then compares its decoded value exactly with the pinned `_ISSUER`. No URL normalization, trimming, case folding, alternate scheme, port equivalence or second decoding is applied.
- Exact equality inherently admits only the fixed nonempty ASCII issuer value; it does not relax scalar shape or size rules. Existing raw request/target limits and the eight-field cap remain unchanged. Unknown fields remain rejected, including when a valid issuer is also present.
- Issuer validation precedes state/response validation and consumption. A wrong issuer cannot cause token exchange or consume a denial; matched denial with exact or absent issuer remains supported. State comparison, issued/returning-client binding, replay/expiry checks and parser return shape are unchanged.
- The only changed source symbols are `_SOURCE_DOC_HASHES`, `_CallbackCategory` and `_Attempt.parse`. Independently compared ASTs confirm every other source function/constant and the remaining `_Attempt` methods are unchanged, including token/grant/JWT/nonce validation, PKCE, fixed destinations, transport limits, registry controls, billing gates, durable admission and memory preflight. Evidence: `static-scope.json`.
- `issuer_mismatch` is a fixed enum member. The listener creates the fixed count map from that enum and saturates counts at 100; no other enum consumer needs a new branch. Receipt construction passes that bounded map without introducing request names, values, lengths, URLs, headers, exception text or token data. Generic browser response bodies/headers remain unchanged. Real-listener negative tests verify fixed map equality, persisted/output canary exclusion and generic rejection text.

No concrete defect, security bypass, unsafe new destination, diagnostic leak or guard regression was found. The review does not treat a public issuer as a secret or require constant-time equality for it; state still uses its existing constant-time comparison.

## Actual verification

| Check | Result |
| --- | --- |
| Full candidate OAuth suite |54 tests passed in 17.644 seconds; `green-oauth-tests.log` |
| Memory-control regression suite |7 tests passed in 1.811 seconds; `green-memory-tests.log` |
| New issuer tests on prechange source |6 tests, 21 assertion failures; no collection/runtime errors; `feature-red-issuer.log` |
| Extended actual CLI on prechange source |1 test, 1 assertion failure; `feature-red-synthetic_cli.log` |
| Copied guard mutations |6/6 detected by assertions; `probe-results.json` |
| Source/test scope check |Only intended source symbols changed; 54 total tests, six added, none removed; existing CLI assertions retained |

Commands actually executed:

```text
/tmp/raggard-resume-02/candidate-venv/bin/python -I -B -m unittest discover -s evaluation/oauth/tests -v
/tmp/raggard-resume-02/candidate-venv/bin/python -I -B -m unittest discover -s evaluation/oauth -p test_memory_guard.py -v
/tmp/raggard-resume-02/candidate-venv/bin/python -I -B /tmp/raggard-resume-05/oauth-issuer-review/run_probes.py
```

The suites ran from `/tmp/raggard-resume-05/oauth` with approved execution outside socket/temp-directory sandbox restrictions. No sandbox failure was hidden or substituted for a behavioral result in this review. Probe scripts mutate only review-owned copies. Exact commands and expected/actual exit statuses are recorded in `probe-results.json`.

The six caught mutations skip issuer equality, normalize trailing slashes, require issuer presence, skip duplicate checks, skip unknown-field checks, or skip state verification when issuer is present. Every mutation failed an assertion, not import/setup/runtime collection. The prechange feature-red selection includes all six final issuer tests; this explains its 21 failures versus the implementation's earlier five-test/20-failure record. These are compatibility feature-red controls, not a claim that the prechange code met the newly approved contract.

The full green suite exercises actual synthetic loopback acceptance with absent/exact issuers, returning registration, matched denial, invalid-denial recovery, wrong-state rejection, replay/expiry and real subprocess CLI modes. Invalid issuer variants produce zero token/catalog/response attempts. Replay adds no exchange; the valid initial callback exchanges once. The CLI's exact and absent modes both preserve authorization-only behavior and confirmed synthetic cleanup.

## Test-value audit

Retain all six additions and the extended CLI test. They guard distinct externally observable contracts for the newly accepted issuer shape. The replay/expiry and wrong-state cases are valuable despite earlier no-issuer tests: a faulty issuer-specific branch could bypass those guards without breaking the old shape. Extending the existing CLI test avoids a duplicate test path. No new production seam exists solely for tests.

Mechanical checks found no assertion-free methods, test removal, suppression marker, source-grep inventory or export-list assertion. All 47 untouched existing test method ASTs match; the sole modified existing CLI test retains its original four assertion calls inside the two-mode loop. No retirement/rewrite candidate is justified. Production/test LOC removed: 0/0.

Full value cards and sidecar: `gstack-state/projects/mmarti8895-raggard/test-audit-issuer-final.md` and `.json`. Gate inventory: `test-gate-inventory.json`.

## Independent review and evidence limits

Fresh native child `issuer_adversarial` completed a separate source/caller review with no findings. Its 6,383 offline checks include 3,178 distinct wrong issuer values across success/denial responses and in-memory listener rejection recovery. Details and code: `adversarial/report.md`, `adversarial/probe.py`, `adversarial/results.json`. Those listener connections were in memory; this parent's unittest run supplies the real-loopback evidence. The child reviewed fixtures in summary mode only, while this parent read the actual changed tests. Native separation is not independent-model coverage.

Installed `review` and `test-audit` skills were reused from the prior invocation's still-loaded instructions. New state was isolated under this directory. No telemetry, global settings, upgrades, external Claude/model/provider calls, real credentials, real callback/browser state or live OAuth were used. Outside-model coverage was explicitly disabled by scope and is not credited.

The owner's reported public `iss` observation and recorded unknown-parameter rejection motivate this correction; this review did not inspect the real callback or independently reproduce the live failure. Verification uses synthetic signed tokens and substituted outbound HTTPS/process preflight where stated. No live provider eligibility, consent acceptance, billing settings, SSE compatibility or remote revocation is established. The memory tests do exercise the local kernel controls in isolated credential-free child processes.

Completion: DONE. Recommended next task: lead integration of the frozen patch and evidence/traceability updates. No broader unknown-field tolerance or inference permission follows from this report.
