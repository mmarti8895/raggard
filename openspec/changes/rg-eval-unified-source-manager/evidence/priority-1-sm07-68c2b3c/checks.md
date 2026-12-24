# Priority 1 verification on Windows

23 December 2026. Clean start at `68c2b3cf003fc7008e5c125149a400ac2fec263f`, initial-scaffolding. OpenSpec 2.4.1 reported spec-driven, all four planning artifacts done, ready, 0/10 tasks. The [picker handoff](../priority-1-picker/results.md#open-acceptance) limits this checkpoint to verification. The lead owns the new evidence and verified task marks. No application, dependencies, historical evidence, permissions or paired authority changes.

## Recovery before verification

- Checked the nine raw planning files, review.sha256 digest `387be8034f7d17355454c65b504a74000eba99b54cf3281d46af93571de260ab` and planning aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f`. Use [planning integrity](../../review.md#planning-integrity) to verify after task marks.
- The prior [picker manifest](../priority-1-picker/inputs.sha256) matches commit `a04a88bbdff83fa6d4266dcffc75661d30dc4d11`, SHA-256 `85fa6f7f6e97c23102e668019c20c9784b62aff22769e8bb54c6647a232772c0`. Of 471 paths, 469 matched the starting checkout. The only changes were nexus/tests/postgres_authority_supervisor.py and nexus/tests/test_postgres_authority_supervisor.py. Both are outside the chooser. The independent regression reviewer confirmed the diff and all 51 installed package versions against the lock.
- In a disposable tree, substitute only the original two blobs from that commit using git cat-file blob. All 471 digests matched. Follow [picker recovery](../priority-1-picker/recovery.md) in the same copy with these two substitutions for the older manifests too. The reverse patch passed its check and applied there to eight files. All 333 and 307 older entries verified. Confirmed disposal. For replay after task updates, use the original tasks.md from the starting commit in that copy as well. Never reverse the checkout.

## Checks on unchanged product code

Use [the command groups](../../verification.md#commands-from-the-repository-root) at the repository root with npm offline, browser downloads disabled and OpenSpec telemetry disabled. Node 24.14.0, Windows Git 2.53.0.windows.1, Python 3.10.11, Playwright 1.60.0, locked Chromium revision 1223. No new code required a red test. [Original failures and corrections](../priority-1-picker/results.md#red-and-green) remain historical.

| Group | Observed result |
| --- | --- |
| U and F | 72/72 and 41/41 passed, no skips. The first U output formatter could not print Unicode to the console. Repeated with Python -X utf8 and captured both exit codes as zero. |
| B | All three scripts exited zero twice. Chooser keyboard, axe and offline tests passed. Directory review found 3 eligible files, 70 bytes and 3 skipped. Two byte slices verified, refresh reused 1 and indexed 2. Withdrawal, recovery and focus passed. Integrated desktop, tablet and mobile checks passed. See [listening results](results.md) for separate speech evidence. |
| G | Offline lint and npm test passed. 503 passed, zero skipped, failed or cancelled. Lines, branches and functions all 100% overall and for source-manager.mjs. Counts overlap U and F. Governance 16/16 and cache exclusion 6/6 with .venv/Scripts/python.exe for cache. All exits zero. |
| Planning | Compared all 24 scripts/sandbox.py INPUTS after LF normalization in a temporary tree with git show HEAD:<path>. Ran python -I -B -X utf8 scripts/verify_planning.py --root <copy> --self-test. Passed 178 requirements, 67 tasks, all nine rejection controls. Verified temporary tree removal. |
| W and Windows P | Historical [picker ledger](../priority-1-picker/results.md#regression-ledger) only. Independent review found no changed chooser, paired harness, fixture, launcher or lock input affecting those controls. No new grant or live database operation. |
| Linux P | Ubuntu 24.04 still lacks native Node and Chromium. Git 2.43 rejects --no-lazy-fetch with exit 129. No native parity result. [Prerequisites](../priority-1-verification/linux.md) remain a separate decision. |

For B set SOURCE_SHOTS, COLLECTION_SHOTS and NEXUS_BROWSER_SHOTS to new private absolute temporary directories. Compared all 60 PNGs with the [retained captures](../priority-1-picker/results.md#fresh-browser-checks). First run had 51 byte matches. A second run measured pixel variation using the installed Playwright PNG decoder. The same 60 filenames and dimensions yielded 50 byte matches. Differences ranged from 3 pixels in chooser/zoom.png to 834 pixels in integrated/desktop-runs.png. Other differences were in folder denied, pending and review-1440, integrated mobile and tablet Runs and Studio, and tablet capacity. No exact image identity claim. Both temporary trees removed. Native 200% zoom and visual review are from the earlier unchanged Windows UI. No change to prior captures.

The two earlier Playwright directories identified in [the initial evidence](../priority-1/results.md) still existed on read-only inspection. No deletion attempted. Their independent disposal and Linux parity remain open for group closure.
