# Priority 1 picker correction

Local Windows evaluation, 23 December 2026. OpenSpec 2.4.1 reported spec-driven, four artifacts complete, ready, 0/10 tasks. The correction covers Tasks 1.1 to 1.5 only. No later group, public operation, storage, permission, security or dependency change.

## Recovery and scope

On initial-scaffolding at bb3a7a8a9e8e8aff50cfdea0ba3fcc06ff218719, both raw checkpoint sets matched before edits. Verified the nine planning files and aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f` and review.sha256 file `387be8034f7d17355454c65b504a74000eba99b54cf3281d46af93571de260ab`. Preserved the historical records, uncommitted work and task marks. [Recovery procedure](recovery.md) retested using a disposable copy. All 333 and 307 digests matched after applying the recovery patch there. The temporary copy was disposed.

The lead integrated eight files. nexus/app.mjs owns the existing folder gate and feedback. nexus/app.css styles the step and disabled picker. nexus/source-manager.mjs provides singular and plural forms and checks missing names and text after inspection. Tests changed in nexus/tests/dom.test.mjs, collection-browser.mjs and source-manager-browser.mjs. Updated the root and Nexus README walkthroughs. The remaining changes are local verification artifacts.

## Behavior and review

- SM04, SM05, SM07. The picker previously combined the two prerequisites into one generic message. The adjacent instruction and existing live status now distinguish both missing, name only missing, acknowledgment only missing and ready. The picker references both the step and the explanation of Choose Files. A nonblank name and acknowledgment are still required. The ordinary review and explicit publication checks remain in place.
- SM02, SM03, SM05. Singular counts follow the current number of loose files and collection children. Blank inputs request the missing name, missing text or both. The original content checks, masking and budgets still apply.
- SM06, SM07. A failed scan had an intermediate ready message before correction. Reset now restores the picker without announcing readiness on that path. Failure focus stays on the error. Review, chooser cancellation, re-selection and withdrawal were exercised.
- SM01 and local SM09. Existing standalone choices, read-only boundaries and independent authorization remain unchanged. The controlled test driver responds only to the intended input. For directory it supplies a synthetic nested directory. For file it supplies two separate synthetic files. Other picker events are refused.

Independent architecture review identified that scan reset must never re-enable selection or unlock publication. Security review found no authority regression and flagged a possible stale live message. A new DOM test reproduced it. Regression review identified a hidden-description false positive. Browser tests now require visible adjacent guidance with checkVisibility and containment, including the initial state and re-enabling via Space. Final independent engineering and visual review found no remaining blocker in these changes. Speech requires operator evidence separately.

## Red and green

Using the [exact command groups](../../verification.md#commands-from-the-repository-root) under Windows Node 24.14.0, Git 2.53.0.windows.1, Python 3.10.11 and the existing venv for cache checks, Playwright 1.60.0, Chromium 148.0.7778.96 build 1223.

~~~powershell
node --test --test-name-pattern="failed scans never|a file count|blank drafts|folder picker describes|one child stays" nexus/tests/dom.test.mjs
node nexus/tests/collection-browser.mjs
node nexus/tests/source-manager-browser.mjs
~~~

The first targeted run before application edits failed four tests with exit 1. The two Chromium commands also exited 1 on the folder and blank-text messages. The fifth targeted test was added during review before fixing the stale notice. It independently exited 1. All five now pass and both browser commands exit 0.

| Check | Observed failure | Passing result |
|---|---|---|
| Collection name present | Name your folder and review the export first. | Check the folder review box above. |
| Name present with spaces as text | Enter a name and source text. | Enter source text. |
| Remove one of two files | 1 files | 1 file |
| Review one child | 1 eligible files | 1 eligible file |
| Failed scan | Checking folder, Choose a folder to review, correction | Checking folder, correction, error focus |

## Fresh browser checks

[Missing acknowledgment](folder-disabled-1.png), [enabled picker](folder-enabled-1.png), [nested review](folder-review-1.png), [added](folder-added-1.png), [320px light](narrow-320-light-review.png), [390px dark](narrow-390-dark-ready.png), [blank text](light-invalid.png) and [single file](light-review.png). All 130 retained PNGs use synthetic fixtures or the built-in local guides.

- B. Locked Chromium passed chooser keyboard, offline and axe checks, actual nested directory review, citations, refresh and withdrawal and integrated desktop, tablet and mobile checks. Three eligible files totaling 70 bytes, three skipped, two original slices checked. Replacement reused one and indexed two. Also checked 32 combinations of four picker states at 1440, 820, 390 and 320 in light and dark. Each passed axe, horizontal overflow and visible guidance or keyboard focus checks. For screenshots use fresh SOURCE_SHOTS, COLLECTION_SHOTS, NEXUS_BROWSER_SHOTS and PG_SHOTS directories.
- Repeated the [native zoom method](../priority-1-verification/zoom.md) in Edge 159.0.4402.78. Viewport 1416×808 became 708×404 at fixed 1440 outer width. DPR changed from 1 to 2 with CSS zoom and visualViewport scale unchanged at 1. Both themes passed at 100% and 200% for Folder. Only consent, spaces, only name and clearing the name all disabled selection. Both orders enabled it and Tab reached the picker. Enter produced a directory chooser. Supplying a synthetic Orchid lab directory with north/README.md and south/README.md produced two distinct paths and one additional collection. No publication before approval. Keyboard submission focused doc:3 or Sources. [200% disabled](folder-disabled-2-dark.png), [enabled](folder-enabled-2-dark.png), [review](folder-review-2-dark.png), [success](folder-added-2-dark.png). At 200% with Paste Text and Files, blank feedback, long wrapping, reachable confirmation and Sources focus passed. Temporary profiles and fixtures were removed.

## Regression ledger

Group counts overlap. All commands below ran locally without dependency changes. Environment-specific Linux verification remains outside these results.

| Group | Fresh evidence |
|---|---|
| U | 72/72 tests passed, exit 0. |
| F | 41/41 passed, exit 0. |
| W | 162/162 passed, exit 0. Synthetic paired database Chromium script passed approval, citation, refresh, cancel and withdrawal at all three widths in both themes, exit 0. |
| P | 42/42 Node and 20/20 Python tests. Sources and bridge Chromium scripts exited 0. Windows cmd help exited 0. The two documented example queries returned three claims and three evidence items, then zero and zero, both exit 0. |
| G | Offline Nexus lint and unit commands exited 0. 503 tests, zero failures. 100% lines, branches and functions including source-manager.mjs. Planning controls 16/16 and cache exclusion 6/6 passed using the previous [venv command](../priority-1-verification/results.md). LF planning self-test matched 24 HEAD blobs, 178 requirements and 67 tasks with all nine rejection controls passing. Temporary copy removed. git diff --check exit 0 with the existing README line-ending notices. |
| OpenSpec | [Offline strict validation](../../review.md) of this change and whole tree passed, 32/32 items. This validates schema and structure only. |

Windows parity exited 0 with 84 HTTP, MCP stdio and Python comparisons through the existing launchers. Both raggard.cmd and raggard.ps1 matched the independent 21-file fixture at 0f078b04f53d11cd9b3250b3fb01dac54f7006b2, docs/guide-20.md line 2, bytes [11,25). Absent and excluded queries were empty, withdrawal refused access and a freshly approved agent pair succeeded. Folder and synthetic database markers stayed isolated before, during and after withdrawal. Lifecycle rechecked line 1001 against raw bytes with one rebuild, one reuse and no old term.

## Open acceptance

The [listening protocol](listening.md) was rehearsed using test-owned inputs with explicit delivery to the correct picker. The first rehearsal intercepted the wrong indexing yield and timed out. After narrowing it to loose files, the test reviewed both nested paths, approved one folder, cancelled two loose files while keeping four total sources, then retried to six with focus on doc:5. Verified browser closure, listener shutdown, temporary profile and fixture disposal. A fresh supervised listening session has not been confirmed. No spoken pass is claimed from this rehearsal. The earlier listener report about the disabled folder control prompted this change.

Keep SM07 and the linked Priority 1 tasks open pending actual listener observations. Linux parity remains blocked by the [existing tool prerequisites](../priority-1-verification/linux.md). The two previously identified Playwright directories remain present under read-only inspection. No deletion attempted. The reviewed correction introduced no new release, production or security decisions.

Next, use `$openspec-apply-change rg-eval-unified-source-manager` for Priority 1 verification only under E then D. Verify this sibling's inputs.sha256 and follow [recovery.md](recovery.md). Run the synthetic listening sequence with a present operator, collect actual spoken phrases or omissions, and recheck any invalidated results. No application changes, downloads, installations, deletion of earlier leftovers or later groups under that scope.
