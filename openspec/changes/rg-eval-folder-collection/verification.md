# Verify the proposed collection workflow

Future Prompt D work only. The [review record](review.md) separates observed baseline results from these acceptance tests. Use the [operator walkthrough](interfaces.md) and the [requirements](specs/nexus-folder-collection/spec.md). Record one red result, exact green rerun, real observation and independent disposition per [task](tasks.md). Existing denial controls may already pass. Preserve them. Missing tools, missing imports and unrelated crashes do not constitute behavioral failures.

## Reproduce the synthetic case

Use a test-owned temporary parent with spaces. Use actual local Chromium and a native directory input. For automation set the directory on the real control. Do not flatten the files into an array with invented relative paths. Confirm that the browser delivered the intended hierarchy. A separate manually operated or independently driven walkthrough tests the native chooser and cancellation. Use synthetic names and bytes only. No models or public services.

Fixture A is a curated folder named **Orchid lab**. Give it the collection label **Field notes**. The following strings use JSON escapes and have no implicit final newline.

| Relative path | Content | Expected |
| --- | --- | --- |
| north/README.md | `"North only."` | 11 bytes |
| south/README.md | `"\uFEFFCafé 🍐.\r\n  Orchid opens.\r\n  Orchid opens."` | 48 bytes |
| south/guide.txt | `"Spare note."` | 11 bytes |
| diagram.svg | `"<svg/>"` | Unsupported before reading |
| binary.txt | `"x\u0000y"` | Binary |
| restricted.md | `"password = synthetic-example"` | Private, no derived record |

Six delivered, three eligible, 70 eligible bytes. Five passages in this group. The SHA-256 of south/README.md is `6568e3b857473eff58ff8ba424d43d1a03603214633d68fd7366cc3137712f29`. The compact ordered folder-v1 tuple from [the contract](interfaces.md) yields `73085735bae8f65d1ead297b98000b080501f70913a14264b6aecee4d12e5d5b`. The two occurrences are lines 2 and 3 at [18,31) and [35,48). Verify with original byte slices outside the implementation. Set the result limit high enough for both occurrences. Search for `MissingQWZT99` as the miss. Add a separately controlled ordinary note containing Orchid and a unique decoy to prove isolation.

For B, keep north unchanged, replace both Orchid tokens with Violet, remove south/guide.txt and add south/new.txt containing `"New note."`. Keep exclusions unchanged. Expect one each added, changed, removed and unchanged. Verify one reuse and two builds, equal to a clean B import. Search the scoped folder for Orchid and Spare after refresh. Each is a miss. Violet must match the new revision. Retry the identical B after interruption with a fresh approval and no cancelled cache. A clean B and a retry after cancellation each build three children and reuse zero.

## Acceptance matrix

| Task and requirement | Test first and verify in the product | Proof and reviewer |
| --- | --- | --- |
| 1.1 · Select one bounded folder safely · FR-01, RIH-01/05, CW-01/04 | Reject missing hierarchy, multiple roots, traversal, device paths, NFKC aliases and separators, duplicate file, ambiguous ancestor, control, malformed Unicode and a private root. Deny markers even as the last entry. Accept distinct README paths. | Metadata and read spies show zero reads for malformed lists. Check unsafe name and old ordinary-name collision. Security. |
| 1.2 · Review eligible files and capacity · FR-02, RIH-05, CW-01/02/04 | A reconciles, generated and hidden children get zero reads, unsafe text gets zero indexed rows. Test invalid UTF-8, key, email, no eligible children, failed inspection, denied read and short read. | Private sentinels absent from DOM, status, logs, requests, persistence, index and evidence. Security and engineering. |
| 1.3 · Review eligible files and capacity · FR-02, CW-01/02 | Exact and one-over entry, metadata, path, file-byte, aggregate-byte, document, UTF-16 and passage budgets. Disabled 600 plus enabled 600 stays stored, re-enabling both fails. Refuse disabled replacement of 1,001 passages. | Distinguish the first limiting budget. No silent truncation or unrelated mutation. Isolate each bound with synthetic metadata when a different bound dominates, such as 400,000 bytes versus 100,000 UTF-16 units. Recheck combined rejection in the UI. Engineering. |
| 2.1 · Select one bounded folder safely · RIH-01, CW-01/08 | Current dialog offers no folder control. Exercise File, Paste, chooser, unsupported picker, dismissal, denial, naming, correction, ordered tree, skip counts, review and empty state. | Browser path and no pre-confirmation result. Match file and path totals to A. UX. |
| 2.2 · Publish only an approved complete snapshot · FR-02/03, RIH-04, CW-01 | Hold a read and the final indexing unit. Cancel separately, launch an identical retry, release old success and failure. Inject clock expiry, policy drift, changed name and changed capacity. | One concurrent read maximum. No late publication, stale focus, partial answers or duplicate group. Confirm once, group count and child slots reconcile. Engineering. |
| 2.3 · Retrieve and cite a specific child · FR-04/08, RIH-05, CW-02/06 | Search only A for Orchid, the decoy, an exact phrase and a miss. Lower Studio input limit below three, then restore. Verify both repeated occurrences and evidence under different selections. | Check raw SHA-256, path, line, range, claim, displayed mode, isolated budget and diagnostics. No false miss on denial. Verify a second differently named group with identical paths and content. It has the same snapshot digest but a distinct identity and no shared reuse. Removing one leaves the other searchable. Architecture. |
| 3.1 · Refresh explicitly and withdraw immediately · FR-03, RIH-04/06, CW-01/04 | A to B, identical retry, same-size edit, rename, different root with the same label, stale success, failure, no files and cancelled re-selection. Revoke before replacement reads. | Session states and cache count assertions, clean equivalence, no old search after failed refresh. Regression. |
| 3.2 · Refresh explicitly and withdraw immediately · FR-01/03/08, RIH-05/06, CW-04 | Remove through a citation, review and running operation. Tighten then relax policy. Reuse the label. Navigate back, reload or reopen all dependent views. Contrast deselection. | No previous content in hidden DOM, history, palette, citations, Studio, Knowledge, Executions, storage or late results. Unrelated grants and documents unchanged. Security. |
| 3.3 · Keep folder management local and accessible · FR-09, CW-04/08 | Exercise the walkthrough by keyboard and pointer. Verify status, visible focus, accessible names, dialogs, overflow, contrast, zoom, offline and retry. | Real before/after captures, recorded refinement, rerun and first-time independent verdict. UX. |
| 4.1 · Keep folder management local and accessible · FR-01/09, RIH-01/05, CW-06/08 | Replay separated clients and the full regression suite. Reconcile report with all scenarios and recovery boundaries. | Fresh independent regression verdict, clean disposal and candidate manifest. Lead integrates. |

## Run verification groups

From the root on Windows. Use `npm` and `python3` where applicable on Unix. Run each command separately and record the exit code. The proposed collection test files do not exist before D. The browser harness must use an isolated output directory for sanitized proof. Use current tools only. Never install missing browsers or relax thresholds.

~~~powershell
# U, focused unit checks as the corresponding tests land
node --test nexus/tests/collection.test.mjs nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs
node --test nexus/tests/dom.test.mjs nexus/tests/server.test.mjs nexus/tests/explore.test.mjs nexus/tests/studio.test.mjs
# B, actual browser
node nexus/tests/collection-browser.mjs
npm.cmd --offline --prefix nexus run browser
# P, independent audiences
node --test nexus/tests/sources.test.mjs nexus/tests/connected.test.mjs nexus/tests/workspace.test.mjs
node --test nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
Push-Location nexus
try {
  node tests/sources-browser.mjs
  node tests/bridge-browser.mjs
  python -B -m unittest discover -s tests -p test_nexus_eval.py
} finally { Pop-Location }
npm.cmd --offline --prefix nexus run parity
# G, complete gate
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
git diff --check
git status -sb
~~~

Group G also requires the actual OpenSpec commands in [review](review.md), with strict validation for this change and the entire tree. Run the existing planning self-test on the verified temporary LF inputs exactly as shown in the [review record](review.md#planning-integrity). Do not represent it as a run of the separate read-only sandbox wrapper. Use the repository's current governance for additional required checks. Preserve 100% Nexus unit lines, branches and functions. JavaScript ships as source. No separate build, provider or database lane is introduced.

## Prove isolation and usability

- Instrument the static server and browser before import. Permit only existing local assets and the exact new helper. Assert unchanged CSP, write denial, no collection-bearing transfers, no browser persistence, no service worker, no automatic pairing and no raw data in errors. Check reload and an independent second tab. No real credentials, files or remote requests.
- Pair two independent synthetic audiences using the existing parity harness. First show that `Spare` is a hit in browser A and absent from the independent Git fixture. `Orchid` occurs in both and cannot establish isolation. Query `Spare` by native CLI, HTTP, Python and initialized MCP before, during and after browser removal. A valid independent scope must return the same empty outcome each time. An invented source ID must be refused. Test the positive authorized control alongside it. Verify agent discovery and permissions remain identical. Never pass browser data to these clients beyond intentionally shared synthetic test literals. Check the connected 150-file root, nested ignores, last-batch citations and cancellation separately.
- Use 1440×900, 820×1024 and 390×844 with 200% zoom and both themes. Inspect focus order, announcements and contrast with real Chromium, axe and keyboard traversal. Include blocked, pending, empty, success, conflict, offline, cancellation, failure and recovery states. A first-time reviewer must reach the right citation without coaching. Record CW-08 refinement and retest. Do not claim a real screen-reader or physical device test from emulation.
- Use controlled clocks and held completions for budgets. Capture separate scan, indexing and cancellation timings on synthetic A and the supported maximum, plus file-read concurrency. Compare the unchanged file-import path on the same machine before and after. Do not infer a speedup or invent a ratio for new work.
- Capture exact commands, versions, red/green differences, sanitized screenshots, scope and reviewer findings in a new change-local evidence directory. Verify test-owned folders, grants, listeners and browser contexts are disposed on every exit. Keep screenshots free of identifiers and secrets. Hash final source inputs and evidence separately from the immutable review record. Keep unverified tasks open.
