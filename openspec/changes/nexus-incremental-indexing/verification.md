# RG-EVAL-NEXUS-INDEX verification

Approved scope includes private persistent keyword snapshots for larger Git catalogs. FR-02, FR-03, FR-04, FR-08 and FR-09 receive partial evaluation evidence. Pinned lookup, code navigation and onboarding are prerequisites verified through d7ca03e. No new public request fields or production dependencies.

## Plan and review

The first review separated catalog capacity from the per-request limit. The second checked the connector policy, authority and release boundary. Only explicit indexing permission may write derived terms. Revocation must work before cleanup. Raw Git text and active grants remain authoritative.

The Git reader and ranking tests can run independently in separate worktrees. The lead integrates those parts before changing operator storage and client queries. Tests cover commit movement, authority changes, partial output, parity and recovery. The final pass checks runnable examples, independent review, coverage, planning and OpenSpec validation.

## Task 1.1

The new Git test initially lacked object IDs and the engine test lacked the keywordCounts export. From nexus, `node --test --experimental-test-coverage --test-coverage-include=engine.mjs --test-coverage-include=agents/git.mjs tests/git.test.mjs tests/engine.test.mjs` passed 18/18 at 100% lines, branches and functions. Prettier passed. The engine worker also matched answers and evidence in 108 comparisons with d7ca03e, including ties, Unicode and exact searches.
