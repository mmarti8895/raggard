# SM07 indexing focus verification

23 December 2026. Windows, initial-scaffolding at `68c2b3cf003fc7008e5c125149a400ac2fec263f`. The operator requested completion of accessibility work after the earlier [supervised run](../priority-1-sm07-68c2b3c/listening.md). Scope limited to the reported Priority 1 keyboard defect and its tests. The historical sign-off belongs to the earlier build.

## Failure and repair

In both 1440 and 390 CSS pixels, the focused Add button became disabled. During the first indexing yield document.activeElement was BODY, outside the modal. Held Enter left focus there. The original success and dismissal checks missed the gap.

The [chooser](../../../../../nexus/source-manager.mjs) makes the existing status programmatically focusable with tabindex -1 and focuses it once after writing the first progress text. It stays out of the regular Tab order. Subsequent files update the status without moving focus. Existing approval, cancellation, atomic publication and deadline logic are unchanged. No new command, public API, configuration, dependency or user workflow.

From the repository root with installed tools and downloads disabled, ran both before and after the correction.

~~~powershell
node --test --test-name-pattern="multi-file cancellation" nexus/tests/dom.test.mjs
node nexus/tests/source-manager-browser.mjs
~~~

The DOM test exited 1 with `'' !== 'sm-reason'`. Chromium exited 1 with `Focus left the indexing status`. Both exited zero after the fix. Repeated Enter did not cancel or publish. Tab reached Cancel and Shift+Tab reached the last file summary. Escape returned focus to Add source. Late completion left four sources. Fresh selection and approval reached six. [Progress](progress.png) · [Dismissal](stopped.png) · [Addition](added.png).

## Browser verification

For supplemental checks, use [the two loose synthetic files](../priority-1-sm07-68c2b3c/listening.md#fixtures) and the test's first indexing yield control. Start the existing server on a test-owned loopback port. Allow only that page origin, set the page offline after loading and intercept only the file picker. Approve with Enter held, inspect status focus after two animation frames, repeat keydown, release and check focus again. Inspect status bounds and document width, Tab, Shift+Tab, Escape and release the delayed callback. In these independent runs the count stayed at the original three. Session and server teardown succeeded.

- Locked Chromium passed at 1440, 820, 390, 320 and 720 CSS pixels in light and dark themes. The focus ring stayed visible above the footer actions. [Desktop](indexing-1440-dark.png) · [Tablet](indexing-820-light.png) · [Phone](indexing-390-light.png) · [320px](indexing-320-dark.png).
- For the separate pointer case, click the enabled button, pause both indexing yields and Tab from the status to Cancel. Release the first callback. At one processed and one remaining, Cancel retained focus. Escape and the late second callback left three sources at both 1440 and 390.
- Repeated [native zoom](../priority-1-verification/zoom.md) using Edge 159.0.4402.78 in four disposable headless profiles. At 100% and 200% in both themes the viewport changed from 1416×808 to 708×404. DPR went from 1 to 2 and visualViewport scale remained 1. Same keyboard checks passed without horizontal overflow. Removed each test profile and confirmed absence. [200% light](zoom-2-light.png) · [200% dark](zoom-2-dark.png).
- Independent engineering review found no code blocker and identified possible repeated speech when the live region gains focus. Regression review flagged an assertion that could pass without backward movement. Tightened the check to require the last summary and moved the progress audit ahead of Tab. A second review confirmed the correction and inspected representative focus outlines and unobstructed Cancel controls.

## Regression results

[Commands and group definitions](../../verification.md#commands-from-the-repository-root). Node 24.14.0, Git 2.53.0.windows.1, Python 3.10.11, Playwright 1.60.0, Chromium revision 1223, OpenSpec 2.4.1. No separate build or type checker is defined here.

| Check | Observed |
| --- | --- |
| U and F | 72/72 and 41/41, exit 0. Included in the full unit suite. |
| B | Three scripts exited 0 with private temporary SOURCE_SHOTS, COLLECTION_SHOTS and NEXUS_BROWSER_SHOTS. Keyboard, offline and axe passed. Collection reviewed 3 eligible files, 70 bytes and 3 skipped. Verified original slices, refresh with 1 reused and 2 indexed, withdrawal and recovery. Desktop, tablet and mobile passed. Temporary capture trees disposed after retaining key images. |
| G | npm.cmd --offline --prefix nexus run lint and npm.cmd --offline --prefix nexus test exited 0 after final review. 503 passed, none cancelled, failed or skipped. Coverage 100% lines, branches and functions overall and in source-manager.mjs. Governance 16/16 and cache 6/6 with the existing venv for cache. Verified all 24 LF planning copies with HEAD, 178 requirements, 67 tasks and nine rejection checks. Temporary tree removed. |
| W and P | No changes to workspace, launcher or transport controls. See [prior Windows proof](../priority-1-picker/results.md#regression-ledger). No fresh claim for these groups. Native Linux parity and [prior disposal](../priority-1/results.md) remain outstanding. |

## Recovery

Verified [the earlier 477-entry manifest](../priority-1-sm07-68c2b3c/inputs.sha256) at `80e805e78c755b4f02f56d783cd9bf38bc00918e121fab3fccc8ce7db5344216` before edits, including rechecking [the historical recovery](../priority-1-sm07-68c2b3c/checks.md) and nine-file planning aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f`. After the correction all 477 matched in memory using the above starting commit's git cat-file blob bytes for the three edited files only. Preserve those substitutions during older checkpoint recovery. Never reverse the working tree.

Verify this directory's inputs.sha256 against its separately supplied digest. It covers the 477 prior paths at current bytes, that manifest itself and this directory except its own manifest. Use the prior raw SHA-256 method with sorted UTF-8 repository-relative slash paths, two spaces and LF. Reject duplicate paths and links.
