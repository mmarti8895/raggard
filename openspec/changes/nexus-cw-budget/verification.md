# Local turn budget verification

## 1.1 Baseline

Execution was authorized for local evaluation. Packing was verified at f7e1260 and recorded at ab95284. The existing engine failed three planning checks with a missing planTurn function. The DOM had no disclosure below the question. See the original [desktop](evidence/develop-desktop-regression.png), [tablet](evidence/develop-tablet-regression.png) and [phone](evidence/develop-phone-regression.png) views at develop fecd167.

## 1.2 Calculation and review

Run `node --test nexus/tests/budget.test.mjs nexus/tests/dom.test.mjs`. The synthetic CW-05 counter charges 1,536 fixed input tokens and 2,048 per unique evidence span. Two overlapping excerpts produce one retained range, 3,584 estimated input, 1,024 reply reserve, 4,608 allocated of 8,192 (56 percent) and 3,584 available. No real model count or billing is inferred.

The planner compares permitted packed alternatives with the same template, checks the final complete request and blocks a one-token overflow. Unknown or invalid counts withhold the request. A smaller root or output ceiling prevails. Cancellation retains reported usage. Keep whole ranked spans and disclose omitted overlaps because masked text cannot safely be sliced using original offsets.

Independent review reproduced a missing tokenizer during packing and a misleading count for a reduced pipeline. New tests failed before the fixes. A failed counter now returns Unknown while invalid evidence still fails validation. Selected and searched counts are distinct. A privacy regression also covers correcting an excluded filename after pasting a synthetic credential.

## 1.3 Live review

Use Node 24 and `npm --prefix nexus run browser`. In Chromium, open This turn with the keyboard, ask about adding a source, inspect the citation, deselect all, try again and re-enable one guide. The live form shows current source coverage and question length while model tokens remain unknown. After inspecting the [early phone layout](evidence/phone-before-refinement.png), we removed the repeated source count, shortened the details and kept keystrokes outside the status announcement.

| Width | Details | Empty selection | Retry | Real PRD citation |
|---|---|---|---|---|
| 1440 | [Desktop](evidence/head-desktop-details.png) | [Empty](evidence/head-desktop-empty.png) | [Retry](evidence/head-desktop-retry.png) | [PRD](evidence/8c5d154-1440-prd.png) |
| 820 | [Tablet](evidence/head-tablet-details.png) | [Empty](evidence/head-tablet-empty.png) | [Retry](evidence/head-tablet-retry.png) | [PRD](evidence/8c5d154-820-prd.png) |
| 390 | [Phone](evidence/head-phone-details.png) | [Empty](evidence/head-phone-empty.png) | [Retry](evidence/head-phone-retry.png) | [PRD](evidence/8c5d154-390-prd.png) |

The [excluded draft](evidence/head-desktop-denied.png) and [dismissed dialog](evidence/head-desktop-stopped.png) left coverage unchanged. Five alternating desktop runs toggled the first guide, waited for two animation frames and asserted that two sources remained selected. Elapsed times were 17.4, 15.7, 15.4, 15.9 and 14 ms at develop and 14.5, 15.9, 15.8, 17.1 and 16.1 ms on the updated UI. Frame scheduling dominates these figures. The older UI had no budget panel.

With both earlier ports occupied, a fresh server on 127.0.0.1:8777 served six assets matching 8c5d154 byte for byte. Each viewport imported docs/requirements/context-workspace/PRD.md from that commit, reported 266 selected passages and returned the exact sentence “The reply reserve is a ceiling.” through a clickable citation.

## 1.4 Integrated verification

At 8c5d154 the full npm --prefix nexus test run passed 127 tests with no skips and 100% coverage of lines, functions and branches. npm --prefix nexus run lint and npm --prefix nexus run browser passed, including the keyboard and axe checks at all three sizes. openspec validate nexus-cw-budget --strict passed. The current JavaScript project has no separate type-check or build target. This verifies the local evaluation scope. Production approval and live model reconciliation remain pending.
