# Add Source · Windows evaluation, 2026-12-23

**Partial candidate.** Standalone functionality exercised through 1.5. Keep 1.1–1.5 unchecked because B includes spoken feedback across the sequence. Linux P and disposal also remain open. No group 2 or 3 changes, live connections to providers, new dependencies, public contracts, paired permissions or production qualification.

## Inputs and reproduction

Base `initial-scaffolding` at `bb3a7a8a9e8e8aff50cfdea0ba3fcc06ff218719`. Before edits, OpenSpec 2.4.1 status and apply instructions reported spec-driven, 0/10 done. The [review procedure](../../review.md) gave nine raw inputs, aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f` and review.sha256 digest `387be8034f7d17355454c65b504a74000eba99b54cf3281d46af93571de260ab`. Rechecked six prerequisite plans (9, 8, 11, 10, 10 and amended 10 files) and 281/359 historical inputs including the 54 moves in each. To repeat historical verification use the base Git blobs for group 1 files that have changed, then follow review.md in memory. Preserve the checkout. No competing standalone change.

Use the [exact U, F, B, W, P and G commands](../../verification.md#commands-from-the-repository-root) from the repository root. Use the [strict commands](../../review.md) offline. Windows Node 24.14.0, npm 11.9, Git 2.53.0.windows.1, Python 3.10.11 and existing venv 3.12.10, Playwright 1.60 with Chromium 148.0.7778.96 headless shell 1223. For fresh screenshot outputs set SOURCE_SHOTS, COLLECTION_SHOTS, NEXUS_BROWSER_SHOTS and PG_SHOTS to separate absolute test directories. The stored counterparts are screens, screens/folder, screens/integrated and screens/paired. Never overwrite the candidate.

Start a fresh `node nexus/start.mjs` on free loopback port 8766. If occupied, leave that listener alone and use the following PowerShell command. Open the printed URL and stop this process with Ctrl+C when done.

~~~powershell
node --input-type=module -e "import {createServer} from './nexus/server.mjs'; const s=createServer(); s.listen(0,'127.0.0.1',()=>console.log('http://127.0.0.1:'+s.address().port))"
~~~

Use Sources → Add Source, the composer plus or Ctrl+K → Add Source. Select Files, pick two synthetic UTF-8 text files, edit one row and check counts. Cancel to preserve the original list. Reopen and choose **+ Add to context** once to add both independently. Try Paste Text with a blank and then a valid paragraph. For Folder use a curated synthetic export with two nested README.md files. Name it, attest, select and review, then approve once. Search for a distinct child marker and inspect the citation. Existing Only scope can exclude new material. Clear Only deliberately to search more broadly. Reloading clears tab imports. See the [operator walkthrough](../../interaction.md#operator-walkthrough).

## Behavioral evidence and independent reviews

The lead integrated the shared UI after checking existing contracts and reviewing the plan twice. Native reviewers examined separate concerns. The browser test draft was integrated and exercised locally. Each row records observed failures on the preceding behavior and the corrected results on rerun. The same group commands exercise the final assertions.

| Task and requirements | Red observation | Resolution and green proof |
|---|---|---|
| 1.1 · SM01, SM07 · architecture | DOM and real browser saw zero radios instead of six. Static module returned 404. A retained close callback could dismiss a later dialog, Escape was unclaimed and a modified disabled option mounted the editor. | Reused the modal with one owned selection, disposed stale handlers, validated option identity and scoped cancel. Exact static mapping succeeded, method and query negatives held. All entry points open empty. Locked choices caused no requests. |
| 1.2 · SM03, SM05–06 · engineering | Valid paste remained disabled, budget explanation was empty and invalid label left a synthetic password unmasked. | Independent masking and capacity checks, blank refusal, explicit action only and editor disposal. Dismissal left three sources, one confirmation yielded four with focus on the added source. Late and duplicate events did not publish again. |
| 1.3 · SM02, SM05–06 · security | 21 files lacked the limit reason. Changing a pending batch installed five documents instead of keeping three. A rejected key header resurfaced and a collapsed renamed row still showed the original label. | Clear picker before awaiting reads, erase rejected text, reject unsafe names and aliases, show edits, revalidate reviewed bytes, policy and deadlines, block reentry. 20 distinct files succeed with room, 21 refused before reads, failed final item publishes zero. Real stop retained four documents, fresh two-file review reached six. |
| 1.4 · SM04–06 · architecture | New dialog initially lacked the curated export acknowledgment. | Reused the existing folder checks with separate replacement and suspension. Real picker gave 3 eligible files, 70 bytes, 3 skipped, one collection. Same-basename children retained original slices [18,31) and [35,48) with displayed digest `6568e3b857473eff58ff8ba424d43d1a03603214633d68fd7366cc3137712f29`. Refresh reused one and indexed two. Withdrawal while citing removed access. |
| 1.5 · SM01–07, existing SM08 Only, local SM09 · UX and regression | Switching hid the warning, failed review focused the title instead of the batch and 200% CSS zoom placed the action bottom at 1262 on a 900px viewport. | Preserved warning, corrected focus and redundant labels and constrained dialog height. Bottom became 839px and reverse tab reached the editor. Retained scoped evidence through X, Cancel and Escape. Migrated old locators with disabled-state, race and final-file failure assertions. |

Controls cover safe filenames through 1,024 UTF-8 bytes, 120 UTF-16 label units, 400,000 bytes per file, 20 document slots including reservations, 100,000 stored UTF-16 units and 1,000 selected passages. Loose-file read and indexing deadlines are 8 and 9 seconds respectively. The final folder run measured 39/66 ms for scan/index, 78/358 ms at the maximum fixture and 5 ms cancel to close. These measurements describe one local run.

## Verification ledger

| Group | Actual results on Windows |
|---|---|
| U | 67/67 chooser, DOM and server. |
| F | 41/41 collection, engine, policy, explore and studio. |
| B | All three Chromium commands exited 0. Axe, focus, keyboard, offline interaction and layout assertions passed. The chooser observed zero post-load requests and zero page errors. Actual speech remains open. |
| W | 162/162 unchanged unit controls. Synthetic paired PostgreSQL approval, citation, refresh, cancellation and withdrawal at 1440, 820 and 390 in both themes passed. No live database. |
| P | 42/42 Node and 20/20 Python. Sources and bridge Chromium scripts passed. Final parity exit 0, 84 HTTP, MCP stdio and Python comparisons. Both Windows launchers passed. Native Linux blocked below. |
| G | 498/498 Nexus unit tests, 100% lines, branches and functions including app.mjs, server.mjs and source-manager.mjs. Group counts overlap. Initial Prettier issues corrected and final lint passed. Planning and sandbox unit controls 16/16. Cache exclusion 6/6 using the existing venv because the default interpreter lacks tomllib. No new build or type-check target. Strict change and tree passed, 32/32. git diff --check clean apart from Git line-ending notices. |

For cache exclusion run `.\.venv\Scripts\python.exe -B -m unittest discover -s evaluation/dependencies/cache_exclusion -p test_cache_exclusion.py`. For the existing planning self-test, read the 24 INPUTS from scripts/sandbox.py, replace CRLF with LF in a disposable copy only, require equality with each HEAD blob and run `python -I -B -X utf8 scripts/verify_planning.py --root <copy> --self-test` in that copy. Verified 178 requirements and 67 tasks with nine rejection controls. Temporary copy removed.

Windows CLI RAGFlow comparison found three supporting requirements slices and the unknown engine identifier yielded insufficient evidence. Independent 21-file grants at `0f078b04f53d11cd9b3250b3fb01dac54f7006b2` returned docs/guide-20.md line 2, bytes [11,25), “Orchid blooms.”. Missing and excluded queries were empty. Live withdrawal refused access, Python disconnected with status 0 and fresh grants worked. Lifecycle B at line 1001 matched the raw Git blob after one rebuild and one reuse. The old term disappeared. Browser folder and synthetic database markers stayed isolated from agent readers before, during and after withdrawal.

### Browser evidence

The 98 synthetic PNGs include [empty and unavailable](screens/empty.png), [desktop](screens/files-1440-light.png), [tablet](screens/files-820-dark.png), [mobile](screens/files-390-dark.png), [320 reflow](screens/files-320-light.png), [200% CSS zoom](screens/zoom.png), [invalid](screens/invalid.png), [excluded](screens/excluded.png), [indexing](screens/progress.png), [stopped](screens/stopped.png), [added](screens/added.png), [folder review](screens/folder/review-390.png), [citation](screens/folder/citation.png) and [replacement](screens/folder/refresh.png). Also tested 720×450 reflow. CSS zoom is a layout check, separate from browser toolbar magnification.

Chromium's accessibility tree exposed Files, Folder, Git Repository, Database, Website and Paste Text as named radios and a polite atomic status. Observed “Choose a source type to continue.”, “Ready to add.” and progress containing “Indexing Guide.md” and “2 remaining”. Focus progressed from title to Files, then via arrows to Folder and Paste Text, then to name. Cancel restored the opener. This does not establish actual speech.

## Open controls and custody

- Use a supervised synthetic foreground tab with an existing screen reader. Verify audible names, unavailable reasons, field errors, ready, progress, stop, retry and returned focus. Record spoken observations without capturing unrelated windows. Narrator was present but safe foreground speech observation was unavailable to the headless run.
- Ubuntu-24.04 WSL had Python 3.12.3, no native Node and Git 2.43 rejecting --no-lazy-fetch (129). ./raggard --help exited 4 requiring Node 24+. No verified staged Linux Chromium. The launcher query and full native parity need compatible existing Linux tools or separate provisioning consent. No downloads or installs.
- An early synthetic run intercepted every zero-delay timer, stalling axe. Verified and stopped its Node parent and four Chromium children, then confirmed them absent. Limited the pause to the indexing yield. Subsequent tests finished with browser and server teardown. Two original temporary directories remain, %TEMP%\playwright_chromiumdev_profile-eN6JU6 and %TEMP%\playwright-artifacts-vbjzrK. Matched creation time and test ownership, checked contents (47 entries and empty respectively), no links or live browser users. Automatic approval review rejected removal even after explicit confirmation with only “blocked by policy”. No bypass attempted. Verify independent disposal before closure.
- Changed paths are the two READMEs, nexus/app.mjs, app.css, server.mjs, source-manager.mjs, and nexus/tests/{browser,collection-browser,dom.test,server.test,source-manager-browser,source-manager.test}.mjs plus this change's evidence. No approved planning text or completion marks changed. Hold later work.

## Candidate verification

Use inputs.sha256 in this directory. Each line has the SHA-256 of the raw file bytes, two spaces, a repository-relative slash path and LF. Sort paths by UTF-8 bytes. Hash the complete raw manifest to identify the partial candidate. Inputs include the tracked Nexus tree, three new modules/tests, launchers, documentation, governance inputs and change records including screenshots. Exclude this directory's inputs.sha256 and next.md to avoid self-reference. Recheck each entry before resuming and preserve unrelated edits.
