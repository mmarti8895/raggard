# Raggard selection experiment

[Open the standalone preview](preview.html) in a browser. Press Select all, then clear ROADMAP.md. Alternatively clear everything and select each PRD.md. Use the branch checkboxes to include a subtree. Expand or collapse with the chevron. Toggle the starter guides to compare the same selection against an empty tab.

This is a disposable design prototype with four measured metadata rows. It cannot read a folder, grant access, index files or contact a provider. It does not implement the Nexus change. A simulated empty tab excludes the three guides entirely. Disabling documents in the real product still consumes storage.

## Observed sample

On 23 December 2026 the [Git inspection](../../rg-eval-github-repository-preview/evidence/results.md) used local commit `827a0882c988234e37c5d1ce4e5f90f2626bfa90` of mmarti8895/raggard. Filtered to regular Markdown files under docs/requirements, five files entered the bounded folder simulation. One excluded by privacy inspection. No excluded name or contents in the preview. The two identically named PRDs stayed separate.

| Eligible path | Bytes | UTF-16 units | Passages |
| --- | ---: | ---: | ---: |
| context-workspace/PRD.md | 19,071 | 18,991 | 266 |
| context-workspace/ROADMAP.md | 22,297 | 22,294 | 294 |
| context-workspace/evidence/README.md | 2,818 | 2,810 | 46 |
| resource-integration/PRD.md | 33,969 | 33,967 | 434 |

Reproduced with Node 24.14.0 from the checkout root. Used nexus/agents/git.mjs listGitTree with the pin, explicit scope and an eight-second deadline. Selected regular .md objects and read them with openGitFile at that pin. Re-encoded UTF-8 and checked Git byte counts through nexus/collection.mjs tree and scan using the in-memory bytes and Web Crypto SHA-256. Captured approved rows with engine.mjs splitPassages. No raw documents or absolute local paths in the artifact. Measured the app's three starter guides as 1,206 UTF-16 units and 19 passages.

Ran scan on every nonempty subset of the four eligible files. Passed each result to capacity with the three enabled guides and separately with no existing documents, enabled true and zero reserved slots. Of 15 combinations, 13 fit with the guides, 14 without. The full folder alone failed at 1,040 passages. Removing the 46-passage README left 994 for the folder and 1,013 with the guides. Selecting both PRDs used 53,040 bytes and 700 passages, or 719 combined. The current product does not offer this subset picker.

## Verification

- Ran `node --test openspec/changes/rg-eval-folder-tree-selection/evidence/preview.test.mjs` with the existing Nexus jsdom. The initial harness import went one directory too far. Resolved jsdom through the existing nexus/package.json. A new assertion for visible selected bytes failed before the subtotal fix and passed afterwards. All 32 combinations, including both empty cases, passed. Standard Node coverage glob missed the inline script. Used a disposable NODE_V8_COVERAGE directory and required one preview.inline.js entry. All 18 functions and all 38 collected ranges executed, zero misses. Removed temporary coverage files.
- Ran Playwright with the locked local Chromium offline, loaded the file, checked all 32 combinations, expected totals and mixed parent state. Tested branch selection via Space, independent disclosure, select all, clear, review, Back, Escape and 320px reflow. Zero page errors and no external requests. The first axe run found a checkbox nested in a disclosure and a small target. Moved the checkbox outside the disclosure and increased it to 24px. Final WCAG 2.0, 2.1 and 2.2 A/AA rule selections had no reported violations across initial, over-limit, two-file, dialog and phone states. No screen-reader claim.
- [All selected](over-limit.png) · [Both PRDs](two-prds.png) · [Review](review.png) · [320px](phone.png).
- Independent architecture review identified the privacy risk of displaying names before content checks and the difference between folder and workspace limits. Engineering review identified missing baseline handling on retry, historical pin precedence and hidden selected bytes during excess. The specs now require a full rebuild when no comparison is possible. Git honors the approved full pin. The preview keeps selected bytes visible.
- No Nexus application files changed. Production tests, source-manager task marks and release decisions are outside this experiment.
