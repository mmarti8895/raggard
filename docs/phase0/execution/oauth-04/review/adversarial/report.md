# RG-P0-OAUTH-04 independent adversarial review

Review-only task; no product source, fixture, repository artifact, credential, account, gate, or billing change. Scope: new evaluator absent from base. The full draft `oauth_eval.py` and `memory_guard.py` were read; the complete non-fixture delta to the final snapshot was read. No outside provider or external review process was invoked.

## Snapshot inventory and boundaries

Initial snapshot files and SHA-256, enumerated before source inspection:

| File under `/tmp/raggard-oauth-04/review/snapshot/` | SHA-256 |
| --- | --- |
| oauth_eval.py | b789c2f6c4cbb4953b18bfa24a49323e62e44cefb000725cd3e334c5704a92b1 |
| memory_guard.py | 6db69ea721fed655ab38b7ddd803006a6a9847964fc2776ab7ef02bbbd5c38a2 |
| SHA256SUMS | 54724df5b35575fd301ec31cff037dc19282e7e705b3eb8c69134c8f71c23d26 |
| test_memory_guard.py | a12aa0de0b642645ac4d7c9455d3cace98633236d3b16e4e83bc837f0183076f |
| tests/test_oauth_eval.py | f56af7aea6933c89a12e5c044323b63e1312be5dfcfb0a63f55e7afce570399c |

Final evaluator SHA-256: `33aec0517642e63cc23354a4a346b582eefac1b66fd381399f8089fb39c9462d`. Final memory guard hash is unchanged. Findings below refer to `/tmp/raggard-oauth-04/review/final/oauth_eval.py`.

Required policy sources were read: repository AGENTS.md, SECURITY.md, oauth-04/plan.md, oauth-03/independent-design-review.md, and oauth-03/candidate-b/design.md. The $0 budget and provider-generation-cap deferral remain in effect. The parent's trusted-operator clarification was applied: the billing flag requires explicit confirmation after inspection of the provider app settings, and generic authorization never implies permission to pass that flag. No billing-flag defect is reported.

Reduced fixture coverage: only line/byte counts and test method names were read. No raw fixture/test payloads were read or expanded. Draft corpus: 781 lines, 40,590 bytes, 37 test names. Final corpus: 809 lines, 42,334 bytes, 40 test names. The existing regression corpus was not executed by this reviewer; its assertion completeness is therefore not independently assessed here. Parent runs are separate evidence.

## F1 — Total HTTP deadline does not cover response-header parsing

Location: `/tmp/raggard-oauth-04/review/final/oauth_eval.py:329`, with the first subsequent total-deadline guard at lines 352–355.

Motivating quotes: `response = conn.getresponse()`; `remaining = end - time.monotonic()` occurs only afterward, in the body loop. The design requires a monotonic total deadline that rejects slow trickles, not only socket timeouts.

Concrete trigger: a responding peer sends a valid status line followed by small, valid response headers at intervals shorter than the socket timeout, with aggregate duration longer than the configured request deadline. This is reachable for every fixed endpoint, including inference and refresh-token revocation. A local loopback probe retained the real standard-library HTTP response parser and replaced only the fixed HTTPS connection factory with a localhost HTTP socket; it supplied no credentials and contacted no external address.

Mechanism: `HTTPConnection.getresponse()` parses the status line and all headers before returning. Its socket timeout limits an individual blocking read, not total elapsed time while bytes continue to arrive. Neither the header byte/count check at lines 333–335 nor the monotonic guard at lines 352–355 runs until that parser returns. Consequently the configured 15-second request or 60-second stream deadline does not bound header receipt. The 750-second supervisor is a distinct last-resort worker bound; it does not enforce these per-operation caps and forced termination can prevent bounded cleanup.

Callers/guards checked: `_Transport.json()` joins `chunks()`; discovery, JWKS, token, catalog, response stream, and cleanup all use this transport. Fixed destinations, no redirects, one-dispatch counters, TLS verification, HTTP header limits, body limits, the body-loop clock checks, and the outer supervisor remain useful but do not close this timing hole. The same flaw is present in both reviewed evaluator snapshots.

Verification: `/tmp/raggard-resume-02/candidate-venv/bin/python -I /tmp/raggard-oauth-04/review/adversarial/probe.py /tmp/raggard-oauth-04/review/final/oauth_eval.py` exited 0. With a configured total deadline of 0.1 seconds, immediate headers were accepted in 0.019 seconds (positive control). Twelve harmless headers arriving 0.04 seconds apart caused `deadline_exceeded` only after 0.499 seconds. Each path made exactly one synthetic discovery request, with zero token/catalog/inference/revoke requests. Exact output is `final-probe.json` beside this report.

Classification: FIXABLE. Enforce the absolute deadline during connection/header/body operations, including parser-internal reads, and retain a local slow-header regression with an ordinary positive control. Merely checking the clock after `getresponse()` returns does not bound its runtime.

Severity: Medium
Blocks: yes

## Closed draft observation

The original `_wait_idle()`/`wait()` mutual recursion reached `RecursionError` after 502.98 virtual seconds and 997 accept calls, before the 600-second callback expiry. The final implementation removes `_wait_idle()` and waits iteratively; the same synthetic traffic probe terminates by its explicit 100-attempt traffic bound without recursion. This is not a retained finding.

## Other reviewed paths and limits

Inspected callback state/client/replay/expiry checks; JWT signature/key/claim validation and separate token grants; stable private registration writes and locking; fixed destinations and redirect refusal; stream completion/usage/output bounds; admission before inference; cleanup and sanitized results; process-local memory protections. No additional observable defect was established in these paths. This statement is not live-provider, production-isolation, billing, or complete test-corpus qualification.

The independent probes are synthetic and confined to the owned review directory. No real credentials, existing credential stores, live OAuth, paid provider calls, production code, or gates were accessed. The absent repository `.venv` was not created; probes used the parent's existing locked interpreter (PyJWT 2.15.1). No packages were installed.

Recommendation: Fix F1 before live authorization because slow response headers bypass the evaluator's required total network and stream deadlines.
