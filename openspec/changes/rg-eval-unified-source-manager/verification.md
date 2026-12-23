# Verification and traceability

Prompt C defines expected results. No implementation results are claimed. The normative [scenarios](specs/nexus-source-manager/spec.md) and [tasks](tasks.md) are cumulative. Keep [current quality gates](../../../docs/phase0/VERIFICATION_MATRIX.md). For every behavior run the smallest test first, record the intended assertion failure against the prior behavior, implement minimally, rerun green, exercise the real interface, obtain independent review and repeat affected groups after fixes. A missing module, browser, fixture or permission is a blocker, never a behavioral red.

## Acceptance matrix

| Requirements, upstream references | Tasks and groups | Falsifying case and required proof |
|---|---|---|
| SM01 · FR-01, RIH-01, CW-01/08 | 1.1, 3.1 · U B W | Sources, composer and Ctrl/⌘+K start empty. Check the connected fallback after closing the palette. Six described radios. Simulate forged disabled actions, arrow changes during reads, return to earlier type and stale errors. Assert exact visibility, selection, focus and zero automatic reads, indexing, requests or storage. |
| SM02 · FR-01/02, RIH-05, nexus-cw-import | 1.3 · U F B | One, two and 20 files with enough room, 21 refused before reads. Mixed extensions, duplicate trimmed labels, Unicode aliases, 120/121-unit labels, unsafe original name, generated flag after edit, truncated read, invalid UTF-8, masked text, BOM, CRLF, renamed row, replace picker, remove one, last failure. Compare exact reviewed documents, cited locations and no partial batch. |
| SM03 · FR-02, CW-01/04, nexus-cw-privacy | 1.2 · U B | Blank or over-limit text, whitespace counts, Enter, safe correction, masking and policy tightening. Confirm one note. Inspect reopened text and exact offsets. |
| SM04 · FR-02/04/08, RIH-04/05, nexus-folder-collection | 1.4 · F B | Two README.md children with unique markers, one excluded binary, disallowed name, repository marker, invalid tree, empty, denied and unsupported picker. Verify zero forbidden reads, exact counts, original child byte slice, hierarchy and one Include control. |
| SM05 · FR-02/03, CW-02, nexus-cw-budget | 1.2–1.5 · U F B | Test each documented maximum and one over including metadata, bytes, suspended slots, disabled text, folder-only and combined passages. Count candidates once. Exercise incomplete fields, double click, held Enter, conflicting operation, changed policy, same-length substitution and stale review. Inspect exactly one or zero commits. |
| SM06 · FR-03, RIH-04/06 | 1.2–1.5, 2.2 · U F B | X, Cancel, Escape, OS picker dismissal, timeout and failure at read, last yield and commit boundaries. Deliver obsolete success, error, progress and finally after reopen. Assert unchanged pre-submit state, cancellation before commit, preserved unrelated sources, no automatic retry, released readers, timers and listeners. |
| SM07 · FR-09, CW-08 | 1.1–1.5, 2.1–3.3 · B W | Keyboard-only paths, blocked and all-locked explanations, active field error, status announcements, focus on switch, removal, stop, retry and exit. Inspect accessibility tree, contrast and screenshots. |
| SM08 · FR-03/04/08, RIH-05/06, nexus-cw-retrieval | 1.5 existing Only, 2.1–2.2, 3.1 · F B P W | Distinguish inclusion from scope and actual graph limit. Assert retained authorized history on ordinary deselection and cleared answers on folder deselection. No match from out-of-scope distractor. Remove, re-add same label or reuse position, withdraw, revoke mid-operation, reselect with same-size edit and addition/deletion. Check diff, reuse of unchanged children, unreachable old citations and fresh retry. |
| SM09 · FR-06/09, RIH-01/05, nexus-cw-bridge, nexus-cw-sources, nexus-agent-eval | 1.5, 2.2, 3.1–3.3 · W P G | No bridge, hidden credentials, URL fetch or synthetic live claim. Test mixed roots, status unknown, server pruning before indexing, separate profile test and approval, expired pairing, cross-session messages, denied origin/host/session/CSRF, withdrawal, late release and independent grant survival. |

### Fixtures and proof

Use a private temporary synthetic checkout with spaces, separate disposable paired and agent grants, and test-owned loopback ports only. Reuse existing built-in synthetic parity cases. Use reviewed synthetic Markdown and text notes, same basenames in distinct folders, CRLF, emoji, safe markers, inert HTML and fake secrets. Test policy exclusions with spies before reads, keep excluded names and raw sensitive values out of visible output and evidence. Inspect DOM, hidden panes, status, history, URLs, network, console, browser storage and subsequent retrieval. No raw credentials or real data. Control clocks and pause reads or commits deterministically. Supply true byte sizes and controllable compatible readers for older.md and late.md in DOM tests. Assert the read began before delivering cancellation or switch, then release it late. Replace invalid Save clicks with assertions of disabled confirmation and immediate correction text. No sleeps or automatic retries. Inspect actual cleanup after interruption and remove only verified test-owned resources.

B requires real locked Chromium, axe and keyboard runs at 1440, 820 and 390 CSS pixels in both themes, plus 320 reflow and 200% zoom. Save and visually inspect screenshots of empty, expanded, invalid, ready, progress, stopped, success, citation, scoped and unavailable states. Check wrap, tab order, focus ring and footer overlap. Record actual accessible names, focus, live region messages and a real screen-reader pass for spoken feedback. Record missing assistive technology as blocked for that claim. DOM assertions alone cannot establish speech or visual quality.

### Interface comparisons

| Scenario | Operator / UI | HTTP, Python and MCP | Proof |
|---|---|---|---|
| Tab-only note | Use [walkthrough](interaction.md#operator-walkthrough). No CLI import from tab | No mutation operation. Send an unknown browser-only ID through existing read paths using an independent synthetic grant | Same non-disclosing refusal as unknown ID. No selection, data or grant copied |
| Existing evidence | CLI query below, paired search for the equivalent approved Git marker via parity | POST `/eval/v1/query`, `nexus_eval.query("RAGFlow", ["requirements"])`, stdio `context_query` with the same JSON | Compare scope, revision where supplied, exact supporting excerpt and location. For a paired Git case use `orchid` and repository scope on its own fixture |
| No match or denial | Missing symbol below or unauthorized ID. Exercise paired expiry and withdrawal separately | Same query and selection per supported adapter. Exercise invalid empty selection, unknown ID, stale and timeout cases | Empty claims and evidence on insufficient support. Denial stays distinct from no evidence. No stale result or path disclosure |
| Existing root review | Keep explicit operator preview, confirmed batches, progress and removal workflows | Paired POST `/workspace/preview` with `{}` covers all roots. No equivalent agent write | No invocation from Add. Assert warning before original review and current authority at release |

Example read requests are `{"query":"RAGFlow","source_ids":["requirements"]}`, `{"query":"orchid","scope":"repository"}` and `{"query":"launch","source_ids":["hidden"]}` against their respective fixtures. Reuse the existing deadlines, response envelopes, errors and authorization. Confirm exactly one CLI JSON result, separate diagnostics, no redirected prompts and protocol-only stdio. Browser uploads, operator registration, refresh and withdrawal remain intentionally absent from agent tools. No new OpenAPI operation. Preserve the public REST, Python and MCP schemas. In W verify `sources: true` alone never enables per-root actions and cancelling after replacement never restores the revoked data.

## Commands from the repository root

Check installed tools and launchers first. New test targets are proposed under `nexus/tests/` and introduced by 1.1. Reuse existing fixture helpers, preserve original assertions. Run the applicable tests as introduced, then the whole group on the integrated slice. Record each exit separately. Use existing approved tools only.

~~~powershell
git status -sb
git rev-parse HEAD
node --version
git --version
python --version
.\raggard.cmd --help
.\raggard.cmd query RAGFlow --catalog nexus/example.json --source requirements --json
.\raggard.cmd query '`NoSuchIdentifierQWZT99`' --catalog nexus/example.json --source engine --json

# U
node --test nexus/tests/source-manager.test.mjs nexus/tests/dom.test.mjs nexus/tests/server.test.mjs
# F
node --test nexus/tests/collection.test.mjs nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs nexus/tests/explore.test.mjs nexus/tests/studio.test.mjs
# B
node nexus/tests/source-manager-browser.mjs
node nexus/tests/collection-browser.mjs
npm.cmd --offline --prefix nexus run browser
# W
node --test nexus/tests/sources.test.mjs nexus/tests/connected.test.mjs nexus/tests/workspace.test.mjs nexus/tests/postgres.test.mjs nexus/tests/cli-workspace.test.mjs
node nexus/tests/postgres-browser.mjs
# P includes existing paired boundary regressions even in group 1
node --test nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
Push-Location nexus
try {
  node tests/sources-browser.mjs
  node tests/bridge-browser.mjs
  python -B -m unittest discover -s tests -p test_nexus_eval.py
} finally { Pop-Location }
npm.cmd --offline --prefix nexus run parity
# G
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -B -m unittest discover -s evaluation/dependencies/cache_exclusion -p test_cache_exclusion.py
git diff --check
git status -sb
~~~

Set `COLLECTION_SHOTS` and `PG_SHOTS` for those scripts to fresh, private evidence subdirectories. Have the new browser test write redacted screenshots under the change evidence directory. G includes the [existing verified LF planning self-test](../archive/2026-12-23-rg-eval-folder-collection/review.md#planning-integrity) against the current reviewed base, repository dependency and cache exclusions as applicable, plus [strict OpenSpec commands](review.md). Preserve 100% unit lines, branches and functions, check new modules appear in the report, and audit changed paths for omissions. Run W with the existing approved synthetic fixtures as a regression for group 1. Keep CSS, HTML and real interactions under B. No new separate build, type system or runtime is introduced.

Run native launchers on existing Windows and Linux environments. For the examples below, first place an equivalent synthetic catalog in a test-owned directory named `fixture space` with a `requirements` entry mapped to a synthetic Markdown file in that directory containing RAGFlow. Use the existing protected fixture helpers. The parity harness also exercises disposable paths and independent catalogs. Do not copy a relative-path catalog to another base without preserving its bindings.

~~~powershell
.\raggard.ps1 query RAGFlow --catalog ".\fixture space\example.json" --source requirements --json
~~~

~~~bash
./raggard --help
./raggard query RAGFlow --catalog "./fixture space/example.json" --source requirements --json
npm --offline --prefix nexus run parity
~~~

Record task, scenario, revision, dependency and browser versions, fixture fingerprints, exact commands, red and green outcomes, measured limits, screenshots, evidence comparisons, reviewer findings, fixes, cleanup, changed files, remaining risks and next step under `evidence/`. Missing authorization or tools leave the affected work unchecked. Separate test proof from schema validation. Never relax a gate.
