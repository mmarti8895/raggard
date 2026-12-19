# Local retrieval evaluation

## 1.2 Selection and 1.3 local evidence

Windows, Node 24.14.0, Chromium 148.0.7778.96. The baseline was develop fecd167 and the candidate f94414b. The initial-scaffolding starting revision had identical ranking and agent code to develop. Commands below run from the repository root.

- `npm --prefix nexus test` passed 98 tests with 100% reported line, function and branch coverage. `npm --prefix nexus run lint` and `openspec validate nexus-cw-retrieval --strict` passed. The plain JS modules have no compilation step.
- `npm --prefix nexus run parity -- --workspace` passed 53 HTTP, MCP stdio and Python comparisons including keyword fallback. With `--workspace --semantic` it passed 58 comparisons using locally verified potion-base-8M weights. These include exact identifiers, definitions, direct calls, paraphrases, unsupported queries and the pinned retrieval fixtures. The first assertion expected a Markdown closing pipe beyond the end of the sentence. The corrected check asserts the complete sentence and verifies its digest, source range and claim.
- Keyword retrieval retained support in four of four reference cases. Hybrid retrieval improved from two to four of four. The checks require the actual FR-04 text at PRD.md line 107 in the top three and a claim citing it. They measure these two known questions only. No held-out quality claim follows.
- The conflict test now returns both distinct excerpts once, in order. Candidates are bounded at 1,000 with at most three source files, 100,000 UTF-16 units, 1,000 materialized passages and the same four-second deadline. This cannot guarantee discovery of every contradiction. Replacing each live catalog grant with an empty object after a successful query denied subsequent hits and misses with status 404. The real Git unit fixture also withdraws access while loading the second source and confirms no partial result escapes.

### Local timing and size

Use the catalogs created in verifyWorkspace in nexus/tests/parity.mjs. The three-file set is PRD.md, ARCHITECTURE.md and README.md. The 17-file set also includes nexus/engine.mjs and the 13 files in nexus/agents. On the same host, load each semantic catalog with both revisions of openCatalog. Warm each query once, alternate develop then candidate five times per cell and measure performance.now around query including Git checks. No deadline failures in 80 timed calls. Times are milliseconds, median / worst. Bytes measure the JSON response. The host also ran other tests, so these observations establish the local deadline only.

| Files | Query | Mode | Baseline rank to candidate | Baseline ms | Candidate ms | Response bytes before / after |
|---|---|---|---|---|---|---|
| 3 | Natural | Keyword | 1 to 1 | 140 / 146.8 | 134.2 / 140.4 | 2364 / 2364 |
| 3 | Natural | Hybrid | Miss to 3 | 231.7 / 256 | 145.8 / 150.3 | 1927 / 2445 |
| 3 | Terms | Keyword | 1 to 1 | 135.1 / 145.3 | 130.4 / 147.8 | 1043 / 1043 |
| 3 | Terms | Hybrid | 1 to 1 | 133.6 / 139.4 | 137.5 / 143.3 | 1056 / 1056 |
| 17 | Natural | Keyword | 2 to 2 | 223.4 / 232.3 | 232.2 / 240.2 | 2233 / 2233 |
| 17 | Natural | Hybrid | Miss to 3 | 234.5 / 420.3 | 241.2 / 258.8 | 1702 / 1862 |
| 17 | Terms | Keyword | 3 to 3 | 253.8 / 257.6 | 245.4 / 247.7 | 2012 / 2012 |
| 17 | Terms | Hybrid | 2 to 2 | 249 / 251.5 | 248.5 / 269.1 | 2077 / 2077 |

Natural asks “How does Raggard combine lexical and vector search?” Terms asks “reciprocal rank fusion”. Every trial used one retrieval request, zero generation calls and one local query embedding for hybrid only. Token accounting and provider cost were unavailable. The additional bytes for the natural question include supporting text and its selection explanation. The shorter three-file hybrid run reads one winning source rather than two. The other timing differences were small against Git process variability.

### Browser regression

`npm --prefix nexus run browser` passed on develop and candidate with the existing static UI, including axe, keyboard, empty states, errors, retries, and layout assertions. A second Playwright run served each actual server on an ephemeral loopback port. Dismiss Add source with Escape, ask for an absent term, upload PRD.md from the pinned commit, then ask for “reciprocal rank fusion” and open the first citation with Enter. All six runs showed the expected statement in a readable dialog without horizontal overflow. The pairs are byte-identical. The UI is a regression check only. The real repository ranking ran through the three adapters above.

| Size | Develop | Candidate |
|---|---|---|
| 1440×900 | [Before](evidence/fecd167-1440-citation.png) | [After](evidence/f94414b-1440-citation.png) |
| 820×1024 | [Before](evidence/fecd167-820-citation.png) | [After](evidence/f94414b-820-citation.png) |
| 390×844 | [Before](evidence/fecd167-390-citation.png) | [After](evidence/f94414b-390-citation.png) |

## 1.1 Baseline, 19 December 2026

The operator authorized the local evaluation roadmap. RG-GATE-ARCH is complete in the backlog and recorded in docs/phase0/execution/architecture-approval.json. No external calls, new dependencies, grant changes or API changes are required.

At 0a6b2b6 the two CW-06 fixture catalogs pinned to cdd3c1a17984dd1655328ba09eb8929b6a2db2c1 returned PRD.md line 107 at keyword ranks 1 and 2 for the natural question. Hybrid omitted it from both top threes. The three-file hybrid result included a one-word heading. At 17 files both a heading and directory fragment outranked the supporting sentence.

From nexus, `node --test --test-name-pattern="multi-term|duplicate refill|repeated excerpts" tests/hybrid.test.mjs tests/index.test.mjs` failed all three new cases before the implementation. The third slot contained heading 2 instead of statement 3. The grant returned "Orchid open." three times and omitted the opposing statement. The second source was never read, so the withdrawal assertion failed with "Missing expected exception". Existing mid-read denial tests still applied to the original path.

## 1.4 Integrated verification

At f7e1260, npm --prefix nexus test passed 119 tests with 100% lines, functions and branches. The lint and browser scripts passed all checked files and three viewports. Strict OpenSpec validation passed all 20 changes. There is no separate build or type compiler for these native JavaScript modules. The integrated adapter checks at 610680f passed 58 HTTP, MCP and Python parity cases with --workspace --semantic, plus 18 Python tests at 100% statement and branch coverage. A prior coverage attempt raced file integration and produced a mismatched report. A clean fixed-tree rerun passed.

Independent review led to BOM preservation, read cancellation checks, masking of pasted previews and prefixed credential assignments, accurate mask-marker labels and consistent passage wording. The two additional privacy regressions failed first and passed after correction. The packer assumes authorized input. Bounded retrieval can miss opposing evidence outside the three materialized files. No generator, connected browser or production approval is claimed.
