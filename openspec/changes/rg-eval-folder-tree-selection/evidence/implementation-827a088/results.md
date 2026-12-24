# Folder tree selection • Windows verification

24 December 2026. Prompt D, rg-eval-folder-tree-selection, spec-driven. Three of four [tasks](../../tasks.md) verified. The remaining task includes actual spoken feedback. No listening session was started for this change.

## Try it

In Nexus, open **Add Source → Folder**. Enter a name, confirm your curated export and choose a folder. Use two simple synthetic text files with different words under different subdirectories. Expand a branch, check one file and review the tab totals. Choose **+ Add to context**, open the collection and search only that folder. The selected word should lead to a file citation. The other word should yield no match. On refresh, choose the files again and review the removals before confirming replacement. Reload clears tab imports. See the [walkthrough](../../../../../nexus/README.md#add-a-folder-in-the-local-tab).

## Evidence and ownership

[Decision table](decisions.tsv) • [plan and ownership](todo.md) • [initial verification](inspection.md) • [red tests and review](selection.md) • [native zoom](native-zoom.md) • [snapshot check](reconcile.md)

The lead integrated all eight tracked edits. Independent work on collection.mjs and its tests ran in a separate source copy. The lead owns app.mjs including Help, app.css, dom.test.mjs, collection-browser.mjs, the two READMEs, evidence and verified task marks. The chooser module, public interfaces, limits, authority, PostgreSQL implementation and grants are unchanged. No dependency, API documentation, backend or build change. The repository remains uncommitted. No archive, remote connection, later source-manager work or grant was authorized by this run.

FT01 and FT02 separate bounded inspection from admission. FT03 binds the approved bytes to retrieval and citations. Only an eligible subset can be added. The [one-child proof](integrated-folder/subset.png) and [capacity warning](integrated-folder/over-budget.png) come from the final UI. The 19 final folder captures matched the first 19 Chromium folder captures byte for byte. See the separate native zoom comparison for a capture difference.

## 1.4 checks

- PASS • Refresh starts empty and suspends prior access on receipt. Repeated selection changes preserve comparison state. One omitted and one missing became zero omitted and one missing when rechecked. The two-child replacement indexed one and reused one. The full replacement indexed two and reused one. A cancelled retry rebuilt three with zero reused. Tested removal, suspended name, disabled storage, reserved slots and no restoration after late work.
- PASS • Updated help, [root README](../../../../../README.md) and [Nexus README](../../../../../nexus/README.md). No additional interface or trust boundary.
- PASS • Keyboard, native zoom, axe and reflow at the required widths. Focus and accessibility names were checked separately from speech. The exploratory 160 CSS pixel background overflow remains outside this folder change.
- BLOCKED • The [verification criteria](../../verification.md) refer to the [accessibility contract](../../../rg-eval-unified-source-manager/verification.md). The new tree, mixed state, budget correction and replacement feedback have no verified spoken observations. The earlier chooser listening work predates this tree. Respect the instruction against another narration session. Keep 1.4 unchecked unless matching evidence becomes available or a separately reviewed requirement changes.
- BLOCKED • Automatic execution policy rejected both recursive and file-by-file PowerShell cleanup of the verified test-owned directory `%TEMP%\rg-ft-unit-a7wj6b69`. The only files were nexus/engine.mjs, policy.mjs, collection.mjs and tests/collection.test.mjs. They matched the integrated sources after line-ending normalization. No links. The isolated copy remains. No unrelated cleanup.

## Commands and results

Windows, Node 24.14.0, Python 3.10.11, Git 2.53.0.windows.1, Playwright 1.60.0, installed Chromium and Edge. Offline, loopback, installed tools, local test fixtures. See the [repository command groups](../../../rg-eval-unified-source-manager/verification.md#commands-from-the-repository-root). Set SOURCE_SHOTS, COLLECTION_SHOTS, NEXUS_BROWSER_SHOTS and PG_SHOTS to distinct fresh absolute directories. Never overwrite retained evidence. Counts overlap and must not be summed.

| Group | Result |
| --- | --- |
| U | 84/84 chooser, DOM and server |
| F | 47/47 collection, engine, policy, explore and studio |
| B | All three exit 0. Chooser keyboard, offline and axe. Folder keyboard at 1440, 820 and 390. 18 theme and viewport pairs. Integrated desktop, tablet and mobile. |
| G | 521/521 with zero skipped or cancelled. All files, app.mjs and collection.mjs each 100% lines, branches and functions. Prettier passed. Governance 16/16. Cache exclusions 6/6. |
| W | 162/162 Node. First standalone fixture browser run timed out before saving any shots. Separate diagnostic run with DEBUG=pw:api and a normal run each passed all three retention checks and six journeys, 38 temporary shots each. Cause of first timeout unconfirmed. No change to timeouts or authority. |
| P | 42/42 Node. Sources browser desktop, tablet and phone passed. Python client 20/20. Windows parity exit 0 before and after the final review fixes. Integrated run verified browser-folder isolation before, during and after withdrawal. Only the chosen child was searchable. HTTP, MCP stdio and Python agreed on the selection and retrieval fixtures. |
| OpenSpec | Strict change and full tree passed, 35/35. Apply reports ready with 3/4 complete. Diff whitespace check passed with Git line-ending advisories for READMEs. |

The final folder browser run measured 47 ms to preview and 70 ms to index the small example. The combined maximum took 107 ms and 397 ms, reached 20 slots, 100,000 units and 1,000 passages and held a peak of one reader. Cancel to closed took 7 ms. These are individual local observations, with no performance guarantee.

~~~powershell
node --test nexus/tests/source-manager.test.mjs nexus/tests/dom.test.mjs nexus/tests/server.test.mjs
node --test nexus/tests/collection.test.mjs nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs nexus/tests/explore.test.mjs nexus/tests/studio.test.mjs
node nexus/tests/source-manager-browser.mjs
node nexus/tests/collection-browser.mjs
npm.cmd --offline --prefix nexus run browser
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
.venv/Scripts/python.exe -B -m unittest discover -s evaluation/dependencies/cache_exclusion -p test_cache_exclusion.py
node --test nexus/tests/sources.test.mjs nexus/tests/connected.test.mjs nexus/tests/workspace.test.mjs nexus/tests/postgres.test.mjs nexus/tests/cli-workspace.test.mjs
node nexus/tests/postgres-browser.mjs
node --test nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
Push-Location nexus
try {
  node tests/sources-browser.mjs
  python -B -m unittest discover -s tests -p test_nexus_eval.py
} finally { Pop-Location }
npm.cmd --offline --prefix nexus run parity
$env:OPENSPEC_TELEMETRY='0'
$env:DO_NOT_TRACK='1'
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-folder-tree-selection --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict --json
git diff --check
git status -sb
~~~

The planning self-test used 24 disposable LF inputs from scripts/sandbox.py, each checked against HEAD before running `python -I -B -X utf8 scripts/verify_planning.py --root <copy> --self-test`. 178 requirements and 67 tasks mapped, nine invalid plans rejected. The temporary copy was disposed. The test does not establish production readiness.

Only affected paired checks were in scope. The standalone bridge-browser test uses a separate pinned architecture document and was not run for this folder path. No Linux parity, live database, production build, GitHub integration, external model or release testing. Preserve existing holds. Reconcile [the candidate](reconcile.md) before any follow-up. Keep the change active.
