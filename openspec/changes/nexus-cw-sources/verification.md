# Local source verification

RG-EVAL-CW-SOURCES covers CW-01, CW-04, CW-06 and CW-08. On December 19, 2026 the owner approved the read-only local Git and folder connectors, API, versioned grants and private index after [bridge verification](../nexus-cw-bridge/verification.md). Production and generative inference remain separate.

## Task 1.1

At 5830cfe, `node --test nexus/tests/sources.test.mjs` failed all three scenarios at the old catalog boundary with "Expected a principal and sources." The existing indexed onboarding command on the new checkout rejected 150 files with a maximum of 128. The folder failed Git discovery. The original passages function rejected the 1,001-line fixture at 1,000 passages. Three new browser-client tests found search enabled before confirmation. Existing bridge tests remained green. These are the starting points for the combined HTTP, source, ranking and client regressions.
