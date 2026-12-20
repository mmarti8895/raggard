# Local workspace privacy verification

RG-EVAL-CW-PRIVACY contributes to CW-04 and CW-08. The owner requested execution of the approved local roadmap. RG-GATE-ARCH is recorded as done. The local scope uses the current static service and existing dependencies. No production gate, credential flow, API or persisted policy was added.

## Red and green

On the 0a6b2b6 starting tree, three new DOM checks failed. The synthetic private file was read once instead of zero times. Source removal retained an Oriole answer and history. The privacy action was absent. On develop fecd167 the [live removal](evidence/fecd167-1440-before.png) also left the old answer visible. A later test exposed aggregate growth from masking two documents. That test first reported zero failed projections instead of one.

At 89891c7, the targeted command `node --test --experimental-test-coverage nexus/tests/dom.test.mjs nexus/tests/policy.test.mjs` passed all 12 tests with 100% line, branch and function coverage for app.mjs and policy.mjs. The tests cover ignored files before the reader, masking, policy tightening, locked defaults, inspection failure, saved runs, late reads and aggregate bounds. Disabled sources remain available for later selection. Removal and policy saves clear all previous results in the tab, including unaffected runs, to prevent stale views.

## Live observations

Run `npm --prefix nexus run browser` with the [existing prerequisites](../../../../nexus/README.md#verify). Node 24.14.0 and Chromium 148.0.7778.96 exercised the real local server. Only loopback requests were allowed. The browser suite used its synthetic Oriole fixture and passed automated accessibility checks, width checks and the privacy interaction at all three sizes.

- [Desktop](evidence/89891c7-1440-desktop.png), [tablet](evidence/89891c7-820-tablet.png) and [phone](evidence/89891c7-390-mobile.png) show the local checks. The [first phone pass](evidence/0a6b2b6-390-before-refinement.png) on the working tree wrapped a lock badge. Keeping its text together fixed it. The short title, controls and save action fit on the rerun.
- The [develop query](evidence/fecd167-1440-regression.png) and [updated query](evidence/89891c7-1440-regression.png) returned the identical synthetic Oriole excerpt. The [denied file](evidence/89891c7-1440-denied.png) left the source preview empty. The browser retry accepted a permitted sibling with a typed credential mask. Enabling email masking cleared the previous question. A new search opened the citation with a typed email mask.
- Ctrl+K then Context privacy placed [keyboard focus](evidence/89891c7-1440-focus.png) on the generated-files rule. Three controls remained locked, with an [announced preview](evidence/89891c7-1440-labels.png). Space toggled the setting. Escape then [reopening settings](evidence/89891c7-1440-stopped.png) proved the change was discarded. These captures intentionally show the same default state.
- After removal no Oriole source, answer or question remained in the document. [Executions was empty](evidence/89891c7-1440-empty.png) and [a new pipeline search](evidence/89891c7-1440-retry.png) found a remaining guide.

## Timing

A separate Chromium probe alternated five fresh develop and five head pages on loopback, develop first. Each added Oriole.md with one sentence to the three guides, ran an Oriole query and clicked remove in the source inspector. Timing used performance.now around the synchronous click and DOM assertion, excluding navigation, setup and paint. Develop removal took 2.7 ms median and 3.1 ms worst, with stale answers visible in all five trials. Head removal took 2.3 ms median and 2.6 ms worst, with no stale answer. These end states differ. The probe establishes no speedup.

Develop has no policy save. On head, re-add the same file, disable email masking, run Oriole again, enable masking and measure Save settings through the DOM check for absent answer and history. The five head observations were 3.7, 4.4, 4.5, 4.7 and 3.2 ms. Median was 4.4 ms and worst was 4.7 ms, with no failures. The test checks synchronous invalidation, not a network round trip.

## Limits

The local rules recognize the paths and text patterns in policy.mjs. They cannot guarantee all sensitive data is detected. A file picker supplies a basename only. Parent directories require connector validation. Masking is irreversible in this tab and restoration requires a policy-permitted reimport. The static engine returns synchronously. Controlled late file reads tested dismissal and dialog replacement. Live in-flight service delivery and server-side enforcement remain in L5. Hosted data, token handling and production isolation were not exercised. No operator merge approval is implied.

The isolated worktree passed `npm --prefix nexus test` with 103 tests, no skips and 100% reported lines, functions and branches. `npm --prefix nexus run lint` and `openspec validate nexus-cw-privacy --strict` passed.

## 1.4 Integrated verification

At f7e1260, npm --prefix nexus test passed 119 tests with 100% lines, functions and branches. The lint and browser scripts passed all checked files and three viewports. Strict OpenSpec validation passed all 20 changes. There is no separate build or type compiler for these native JavaScript modules. The integrated adapter checks at 610680f passed 58 HTTP, MCP and Python parity cases with --workspace --semantic, plus 18 Python tests at 100% statement and branch coverage. A prior coverage attempt raced file integration and produced a mismatched report. A clean fixed-tree rerun passed.

Independent review led to BOM preservation, read cancellation checks, masking of pasted previews and prefixed credential assignments, accurate mask-marker labels and consistent passage wording. The two additional privacy regressions failed first and passed after correction. The packer assumes authorized input. Bounded retrieval can miss opposing evidence outside the three materialized files. No generator, connected browser or production approval is claimed.
