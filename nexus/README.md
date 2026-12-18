# Raggard Nexus

Run `node nexus/start.mjs` from the repository root with Node 24 or later. Visit [the workspace](http://127.0.0.1:8766). Stop the foreground process with Ctrl+C. Restart after editing assets. No package install, API key, database, account or build is required for use.

## Try a verifiable question

1. In **Ask Raggard**, deselect the three included guides. Choose **Add source**. Paste a paragraph with a distinctive fact or open a UTF-8 .txt or .md file.
2. Ask using a word in the paragraph. Enter runs the pipeline. Shift+Enter inserts a line break. Click the source name below an excerpt to see the matching terms.
3. Open **Context Studio**. Click or drag **+ Filter** to insert a limit before Answer. Set the limit to 1 and apply. Save a snapshot, edit a node and inspect the difference. Saved filters can be reused together. Ctrl+Z undoes a graph edit and Ctrl+Shift+Z redoes it. Click Run to open the question composer. The question executes when you submit it.
4. Open **Knowledge** to inspect passage origins, search the text and filter selected or excluded passages. **Executions** shows measured step durations, inputs and outputs. Compare two questions using the second selector.
5. Use Ctrl+K or Command+K to find a page, source or recent question. Tab reaches actions, arrows move a focused node and Escape dismisses dialogs. The top bar toggles diagnostics and the source inspector. Drag its divider or use left and right arrows on the focused divider.

## Limits and privacy

This single-user evaluation uses local BM25 sentence ranking. Matches are verbatim extracts. Keyword overlap can return irrelevant sentences or miss synonyms. Confirm important answers against the original. No model runs, token counts, confidence scores or comparative benchmarks are inferred. The graph describes question, source and passage links. No entity resolution service is connected.

The blank network boundary is intentional. The server binds IPv4 loopback and serves only the bundled files. No upload endpoint exists. Browser memory holds at most 20 sources, 100,000 text characters and 1,000 sentences in the active corpus. Questions are limited to 500 characters. Up to 20 executions remain available. Removing a source affects future questions. Older results retain their evidence. Reload clears the session and restores the included guides. Only layout and theme preferences use browser storage. Use non-sensitive test material on a trusted device.

## Verify

Run from the repository root. The lockfile pins development tools only.

```sh
npm --prefix nexus ci --ignore-scripts --no-audit --no-fund
npm --prefix nexus test
npm --prefix nexus run lint
cd nexus
npx playwright install chromium
npm run browser
```

If Chromium is already installed, set `CHROME` to its executable path and skip the browser download. Tests use a separate ephemeral loopback port. Playwright writes screenshots to `nexus/screenshots/`. Unit coverage fails below 100% lines, functions or branches. The lint script checks formatting. The project uses native JavaScript without a type compiler.

## Interface conventions

The Nexus theme in [app.css](app.css) defines canvas and panel surfaces (`--bg`, `--panel`), boundaries (`--line`), text hierarchy (`--text`, `--muted`), interaction colors (`--accent`, `--soft`, `--hover`) and elevation (`--shadow`). Use 12px secondary labels, 14px controls, 16px reading text and 4px spacing increments. Use native buttons and labeled inputs. Keep text alternatives on icon actions. Keep the inspector beside the canvas on wide screens and below it or in a drawer on narrow screens. The theme respects reduced motion. Keep client text escaped or assign it to textContent.

See the [execution record](../openspec/changes/nexus-workspace/verification.md) and [production work queue](../openspec/changes/rg-p0-deps/execution.md).
