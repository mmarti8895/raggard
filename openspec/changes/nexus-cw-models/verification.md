# Test and disconnect a local generator

## 1.1 Authorization and baseline

RG-EVAL-CW-MODELS covers local CW-03, CW-04 and CW-08. The owner approved the portable CPU runtime, Q4_K_M weights, licenses, downloads and local synthetic test API on December 19, 2026. [Bridge verification](../nexus-cw-bridge/verification.md) is the sole required prerequisite.

At b02f3ca, `node --test --test-name-pattern="operator enables|model failure|disconnect interrupts" nexus/tests/connected.test.mjs` failed all three added cases. Pairing omitted the approved model ID. The unavailable model test returned 400 instead of 503. Selection before interruption returned 400 instead of 200. The UI suite had 10 passes and three new failures on missing model settings. Strict change validation passed. No production approval is inferred.
