# Import verification

On 19 December 2026 the operator requested execution of the local roadmap. RG-GATE-ARCH is complete. The change uses the existing static browser and local engine. No external access or contract change is required.

## 1.1 Reproduce

At 0a6b2b6 five new DOM tests failed on enabled capacity, whitespace preservation, overflow, disabled storage and original CRLF. Three original tests passed. Chromium at develop fecd167 rejected a second 600-passage file after the first was unchecked. See [desktop](evidence/develop-desktop-overflow.png), [tablet](evidence/develop-tablet-overflow.png) and [phone](evidence/develop-phone-overflow.png).

## 1.2 Verify limits

The implementation at 562ea08 validates the full stored set and measures only the proposed enabled set. A failed reselect leaves all previous checkboxes intact. Independent review identified UTF-8 BOM loss and an edit race during file reads. Both regressions failed before preserving the BOM and locking draft inputs while reading. Dismissing a pending import and opening a new one cannot populate the new draft. The test also covers an oversized paste and 20 occupied slots.

Run `node --test nexus/tests/dom.test.mjs nexus/tests/engine.test.mjs` from the repository root. The targeted run passed 23 tests before combining with the other changes.

## 1.3 Verify the running UI

Playwright used Chromium against real loopback assets with no interception. Deselect all guides, add 600 archive lines and uncheck the archive. Add a README with a heading, Android command, setup lines and 595 checklist entries. Submit a 1,001-line edit, recover the draft, use Tab and Enter and ask how to create a Pixel7 emulator. Verify the exact command in the citation. The preview showed 8,945 non-space characters, 600 of 1,000 passages, 400 left and unavailable model tokens.

| Size | Reject and retry | Keyboard focus | Result | Source |
|---|---|---|---|---|
| 1440×900 | [Limit](evidence/head-desktop-overflow.png) | [Preview](evidence/head-desktop-preview.png) | [Answer](evidence/head-desktop-answer.png) | [Citation](evidence/head-desktop-citation.png) |
| 820×1024 | [Limit](evidence/head-tablet-overflow.png) | [Preview](evidence/head-tablet-preview.png) | [Answer](evidence/head-tablet-answer.png) | [Citation](evidence/head-tablet-citation.png) |
| 390×844 | [Limit](evidence/head-phone-overflow.png) | [Preview](evidence/head-phone-preview.png) | [Answer](evidence/head-phone-answer.png) | [Citation](evidence/head-phone-citation.png) |

The narrow layout stacks labels and gives the primary action the full width. All previews fit horizontally, the focused action was visible and axe found no violations in the tested rules. The integrated browser suite repeats overflow, keyboard recovery, search and citation in dark mode. The shared [privacy checks](../2026-12-19-nexus-cw-privacy/verification.md) cover denial, empty state and interrupted input.

Five alternating desktop runs measured save click through a verified search result including browser automation. For the single 600-passage README, develop took 110, 83, 103, 73 and 48 ms. The updated build took 110, 92, 89, 71 and 66 ms. With another 600 passages unchecked the updated build took 83, 81, 86, 94 and 97 ms. Develop could not run that last flow. These local observations do not establish a speedup.

## 1.4 Integrated verification

At f7e1260, npm --prefix nexus test passed 119 tests with 100% lines, functions and branches. The lint and browser scripts passed all checked files and three viewports. Strict OpenSpec validation passed all 20 changes. There is no separate build or type compiler for these native JavaScript modules. The integrated adapter checks at 610680f passed 58 HTTP, MCP and Python parity cases with --workspace --semantic, plus 18 Python tests at 100% statement and branch coverage. A prior coverage attempt raced file integration and produced a mismatched report. A clean fixed-tree rerun passed.

Independent review led to BOM preservation, read cancellation checks, masking of pasted previews and prefixed credential assignments, accurate mask-marker labels and consistent passage wording. The two additional privacy regressions failed first and passed after correction. The packer assumes authorized input. Bounded retrieval can miss opposing evidence outside the three materialized files. No generator, connected browser or production approval is claimed.
