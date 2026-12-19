# Local retrieval evaluation

## 1.1 Baseline, 19 December 2026

The operator authorized the local evaluation roadmap. RG-GATE-ARCH is complete in the backlog and recorded in docs/phase0/execution/architecture-approval.json. No external calls, new dependencies, grant changes or API changes are required.

At 0a6b2b6 the two CW-06 fixture catalogs pinned to cdd3c1a17984dd1655328ba09eb8929b6a2db2c1 returned PRD.md line 107 at keyword ranks 1 and 2 for the natural question. Hybrid omitted it from both top threes. The three-file hybrid result included a one-word heading. At 17 files both a heading and directory fragment outranked the supporting sentence.

From nexus, `node --test --test-name-pattern="multi-term|duplicate refill|repeated excerpts" tests/hybrid.test.mjs tests/index.test.mjs` failed all three new cases before the implementation. The third slot contained heading 2 instead of statement 3. The grant returned "Orchid open." three times and omitted the opposing statement. The second source was never read, so the withdrawal assertion failed with "Missing expected exception". Existing mid-read denial tests still applied to the original path.
