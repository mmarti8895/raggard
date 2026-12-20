# Test and disconnect a local generator

## 1.1 Authorization and baseline

RG-EVAL-CW-MODELS covers local CW-03, CW-04 and CW-08. The owner approved the portable CPU runtime, Q4_K_M weights, licenses, downloads and local synthetic test API on December 19, 2026. [Bridge verification](../nexus-cw-bridge/verification.md) is the sole required prerequisite.

At b02f3ca, `node --test --test-name-pattern="operator enables|model failure|disconnect interrupts" nexus/tests/connected.test.mjs` failed all three added cases. Pairing omitted the approved model ID. The unavailable model test returned 400 instead of 503. Selection before interruption returned 400 instead of 200. The UI suite had 10 passes and three new failures on missing model settings. Strict change validation passed. No production approval is inferred.

## 1.2 Implementation and regression checks

From nexus, `node --test --experimental-test-coverage tests/generator.test.mjs tests/connected.test.mjs tests/workspace.test.mjs tests/sources.test.mjs` passed 53 tests. Generator, connected server and workspace client each reached 100% lines, branches and functions. Strict OpenSpec validation passed. Coverage includes exact synthetic payload, opt-in, no redirects, alias and context mismatch, missing or oversized replies, timeout, overlap, disconnect, selection changes, close and expiry. The existing 4 KiB request cap and separate lookup deadline remain intact.

Independent engineering review asked about cancellation during a partially received body. No crash reproduced on Node 24.14.0. A retained request error listener and the new after-headers regression cover cancellation before and after headers and a successful subsequent request. A server-owned model selection version rejects stale tests. The browser also clears output when it changes selections. The probe runs independently from search. The advertised model alias is an operator assertion. Verify the actual GGUF hash before starting the runtime.
