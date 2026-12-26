# Priority 1 verification checkpoint

Local evaluation for rg-eval-unified-source-manager 1.1 through 1.5, 2026-12-23. No application, test, policy, dependency, historical evidence or planning changes. No completion marks. No later work or release authorization.

## Prompt E recovery

Git initial-scaffolding at bb3a7a8a9e8e8aff50cfdea0ba3fcc06ff218719. The same nine tracked edits and three untracked Nexus paths remain covered by the prior manifest. The OpenSpec directory remains uncommitted. Rechecked the [prior evidence](../priority-1/results.md), decisions, approved review, interaction and acceptance matrix against the files. Python and an independent native reviewer using PowerShell verified all 307 raw inputs under [inputs.sha256](../priority-1/inputs.sha256), SHA-256 `13b4ce13c6bf1482b00312c121634b6ae76527a860217b40a799d08238440f82`, and all nine raw planning files. Aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f`, review.sha256 file `387be8034f7d17355454c65b504a74000eba99b54cf3281d46af93571de260ab`. No unexplained drift. No current permissions inferred from old grants.

The cached OpenSpec 2.4.1 status and instructions apply commands in [review.md](../../review.md) reported spec-driven, four artifacts complete, 0/10 tasks, ready. The first unverified criterion was SM07 spoken feedback, part of B for 1.1 and shared through 1.5. Keep dependent marks open. The independent regression reviewer confirmed the old CSS zoom was reset before submission, motivating a separate end-to-end native zoom run.

## Prompt D checks

The [original matrix](../../verification.md) and [prior Windows results](../priority-1/results.md) cover unchanged behavior, launcher and transport cases. The current Node 24.14.0, Windows Git 2.53.0.windows.1 and Playwright 1.60.0 match. Compared all 51 present package versions against the locked package entries. No input changes required repeating the completed Windows parity, F or W runs. Those prior observations are historical. No new Windows grant created.

| Fresh check | Result |
|---|---|
| [Native zoom](zoom.md) with eight screenshots | Passed in both themes including invalid state, correction, keyboard success and restored focus. |
| `node nexus/tests/source-manager-browser.mjs` | Exit 0, locked Chromium 1223 keyboard, offline and axe. |
| `npm.cmd --offline --prefix nexus run lint` | Exit 0. |
| `npm.cmd --offline --prefix nexus test` | Exit 0, 498 passed, 0 failed. 100% lines, branches and functions including source-manager.mjs. |
| `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` | Exit 0, 16 passed. |
| `.\.venv\Scripts\python.exe -B -m unittest discover -s evaluation/dependencies/cache_exclusion -p test_cache_exclusion.py` | Exit 0, six passed. |
| LF planning self-test per previous results | All 24 normalized inputs matched HEAD, 178 requirements and 67 tasks mapped, nine negative controls rejected. Temporary copy removed. |
| `git diff --check` | Exit 0. Git reported line-ending notices for the two previously edited README files. |
| `Invoke-LocalSpec validate $id --strict` and `Invoke-LocalSpec validate --all --strict` | Both exit 0. Change valid and 32/32 items passed. |
| [Ubuntu prerequisites](linux.md) | Native launcher help exit 4. Protected query and full native parity blocked. Separate metadata review only. |

## Supervised speech and cleanup

The first Edge startup tried to read the command line through the browser protocol before automation was enabled. It stopped before testing and closed the server. Retried with explicit automation and verified a foreground synthetic window, test-owned profile and loopback-only page. No desktop audio, personal content or unrelated windows recorded. The window emitted chooser, Files, Paste Text, opener and dismissal signals. The operator's general positive response did not identify spoken messages. The event stream did not establish blank-text error, ready, indexing, cancellation, retry or success. Narrator was off at the end. Closed only the identified disposable window and confirmed profile, artifacts and listener disposal.

A separate headless rehearsal exercised blank text, readiness, controlled indexing interruption with three sources unchanged and opener focus, then successful retry with five sources and focus on doc:3. Narrator was off for the rehearsal. The independent reviewer identified that dismiss restores focus without a dedicated cancellation notice. Listen for both outcomes separately. Do not infer any spoken result from DOM or process state.

The operator then authorized driving a second, dedicated session while they listened. Started Windows Narrator from System32 (file product 10.0.26100.10075) only after Edge reported document focus. The existing Playwright tool used a fresh profile, no ordinary tabs, a same-origin loopback page and offline mode after load. No audio captured. The operator had time to browse disabled descriptions. Playwright selected Paste Text, used Test and three spaces, corrected it to a synthetic note and dismissed. Then Files received two synthetic in-memory files, Guide.md and Orchard.txt. The first indexing yield alone was held for 6.5 s for listening. Escape during that interval preceded the unchanged 9 s deadline. The late callback could not publish. Reopening and confirming the same two files completed normally. The operator-listening intervals paced speech only. Checks waited for actual UI state.

Observed chooser, invalid, ready, focus return, files, ready, indexing and focus return. Cancellation left three sources and the opener focused. Retry reached ready, indexing and addition with five sources and doc:3 focused. Narrator was running at the chooser, interruption and retry. The browser process and DOM observations alone cannot establish what the operator heard. The separate independent acceptance review confirmed that distinction and the lack of an explicit cancellation notice. The spoken sequence covered Files and Paste Text. No separate folder speech observation claimed.

The operator reported that Folder failed to add and clarified that Choose folder was disabled. No specific audible messages were confirmed. The listening results remain unverified for disabled choices, invalid text, readiness, indexing, interruption, restored focus, retry and success. See [the folder follow-up](folder.md) for the reproduced gate and a separate test-driver limitation. Do not close any task based on a running screen reader.

Closing the Narrator window left its process active. A normal process stop did not succeed. With the foreground restricted to the verified test browser or the test Narrator process, the Narrator exit shortcut Insert+Escape was delivered. Confirmed Narrator exited before closing the identified synthetic Edge window. Browser harness exit 0, loopback closed, both supervised test profiles and both artifacts directories absent. No matching Edge processes or test Narrator remained. No elevated operation or system configuration change.

The two historical directories `%TEMP%\playwright_chromiumdev_profile-eN6JU6` and `%TEMP%\playwright-artifacts-vbjzrK` remained present under read-only inspection. No deletion attempted. Disposal remains open.

## Recovery

Verify inputs.sha256 against the independently communicated digest. Each row is lowercase SHA-256 of raw file bytes, two spaces and repository-relative slash path, UTF-8 with LF sorted by path bytes. Entries include all 307 previous inputs, the original manifest, the previous next prompt and new evidence except the self-referential manifest and next prompt. Recheck the approved planning aggregate separately. Never infer authority from the manifest.

Resume only the open checks with `$openspec-apply-change rg-eval-unified-source-manager` under E then D and a current explicit approval. Retain unresolved task marks. The independent reviews covered checkpoint recovery, regression boundaries and visual evidence. No supervised speech or Linux success is claimed.
