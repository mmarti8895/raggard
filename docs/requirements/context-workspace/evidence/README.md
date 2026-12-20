# Add source · Local design review

**2026-12-19 · Nexus cdd3c1a · Node 24.14.0 · Playwright 1.60.0 · Chromium 1440 × 900, 820 × 1024 and 390 × 844**

The first capture shows the running app at [localhost](http://127.0.0.1:8776/). The second and third show an **isolated design trial**. Playwright temporarily changed the browser response for `app.mjs` in its second page only. No deployed files or other sessions changed. All source text is synthetic. The Android example is a search fixture. No commands from it ran.

| View | Observed behavior |
| --- | --- |
| [Current dialog](01-current.png) | Deselect the guides and a 600-passage archive. Adding another 600-passage file still fails with the 1,000-sentence error. The save check includes deselected documents. |
| [Design trial](02-preview.png) | The dialog shows the editable source, 600 of 1,000 selected passages, 400 remaining and 8,945 non-space characters. Extra spaces, tabs and blank lines leave that count unchanged. Model tokens are unavailable. |
| [Saved and queried](03-result.png) | The archive remains deselected. Inspecting the saved README reproduces the fixture text including indentation. Asking how to create a Pixel7 emulator returns the expected command first. Opening its citation verifies the passage. |

**Refinement.** The first preview scrolled to the last checklist item after editing, and the trial badge obscured Search. We returned the preview to the start for review, moved the badge into the dialog and answer, and hid the capacity bar on invalid input. On narrow screens we wrapped the command preview, stacked the counts and widened the save button. Both the [tablet preview](preview-820.png) and [phone preview](preview-390.png) fit horizontally with the primary action visible. Tab and Enter submitted the desktop preview.

The repeat run rejected a single 1,200-passage source. The underlying passage splitter and hard input limits still apply. These captures cover the dialog layout on three viewport sizes and the desktop search flow. Real provider inference, background indexing, complete mobile interaction and independent first-use testing remain pending.

## Repeat

Run from the repository root at the revision above with this evidence folder present. Install the [Nexus test prerequisites](../../../../nexus/README.md#verify). If nothing is serving Nexus at port 8776, use this command in a separate terminal and stop it with Ctrl+C afterward.

```sh
node --input-type=module -e "import {createServer} from './nexus/server.mjs'; createServer().listen(8776,'127.0.0.1')"
```

Run the review. The script replaces the five PNGs here. It exits with an error if the baseline changes, a design hook no longer matches or an assertion fails.

```sh
node docs/requirements/context-workspace/evidence/review.mjs
```
