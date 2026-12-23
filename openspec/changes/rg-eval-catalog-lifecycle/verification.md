# Prove the local lifecycle

## How to read this

This is the implementation plan for one local change. Run [tasks](tasks.md) under Prompt D after approval. The [review](review.md) distinguishes prior evidence from planned tests. The terminal and workspace owners can work independently on 1 and 3. Serialize edits to shared readers, documentation and parity under the lead. Recheck any overlapping active change before work. No production prerequisite is discharged here.

## Program checklist

For each row, use the listed case to make the intended assertion fail before changing behavior. Preserve already passing denial controls. Confirm that the failure is the missing behavior, fix the smallest shared cause and run the same case again. Run the relevant focused group, native surface and coverage gate. Do not count an unavailable dependency as a red test. Use controlled clocks, injected I/O failures and barriers at the last validation and publication checks. Never depend on sleeps.

| Check and requirement | Red case or retained control | Green observation and proof |
| --- | --- | --- |
| C1 · 1.1 · FR-01/02/08, RIH-01/05/06 | Inspect an approved Git pin A, advance HEAD to B and leave uncommitted edits. Include an explicitly approved mixed grant with a live counterpart differing from committed bytes, and a Git-only control with no permission to open the worktree. Try a directory, fake ID and unsafe link. | Full ID A and historical label, uncommitted changes excluded, live file distinct, no existence leak. Capture human and redirected launcher output with spaces and closed stdin. |
| C2 · 1.2 · FR-04/08, RIH-04/05 | Corrupt one count, omit a nonwinner, swap checkout or principal, remove the companion before open and after open. | No false ready on fresh validation. Verify explicit ID versus repository and reuse behavior, including in-memory readers. Test timeouts, exact and one-over limits. |
| C3 · 1.3 · FR-02, RIH-04 | Compare B and intentionally request A. Change a file without changing size, add, remove, rename and exclude. Test zero eligible and unmatched rules separately. | Compare IDs and paths with Git objects. Confirm new scope must be reviewed. No preview write, no inferred path, no empty publication. Existing catalog creation still preserves old grants. |
| C4 · 2.1 · FR-01/03/08, RIH-05 | Change identity after preview. Try another destination, hard link, junction, relative grant pointing to a different file after relocation, access ambiguity and invalid confirmation. | Refuse before mutation. Verify private permissions before and after move. Forced post-move protection failure cannot restore the grant. Compare active paths during a real withdrawal. |
| C5 · 2.2 · FR-03, RIH-04/05/06 | Interrupt before move, after move and before companion completion. Race two withdrawals, stale reservation and publication. Cancel rebuild, fail final link and repeat after lost success. | Inspect paths, file identity and companion digests at each boundary. Never overwrite a destination, delete another writer's files, replay blindly or restore access. Detect a reappearing path. Compare fresh and incremental snapshots, counts and results under the same approval. |
| W1 · 3.1 · CW-01/04, RIH-01/05 | Preview a changed same-size file, removed file, duplicate basename in two roots and new file. Send legacy and opt-in requests, unknown fields, expired cookie, wrong origin and agent bearer. Retain privacy exclusions and check redaction on an untrusted synthetic entry. | Assert exact schemas, status and searchable subset after pruning. Check missing names suppressed. Denied requests reveal nothing. |
| W2 · 3.2 · FR-03, CW-01/04/06 | Hold worker completion across cancel, withdrawal, expiry, reset, later batch failure and a new preview with identical bytes. Release both late failure and late success. | No stale commit, notification or result. Verify active rows, reused counts, pending state, history, chat and citation invalidation. Retry requires a fresh preview. |
| W3 · 3.3 · RIH-01/06, CW-01/04/06 | Interrupt with keyboard only during batching. Fail review after preview. Try zero eligible, no match, offline, timeout and expired pairing. | Verify pre-prune warning, ordered labels, enabled controls, actual focus target, live announcement and disabled stale confirmation. Run axe and inspect 1440, 820 and 390 px captures, zoom and contrast. Check prebuilt pairs lack root controls. |
| P · 4.1 · FR-04/08/09, CW-06 | Change the pin, deny the old catalog during a hit and a miss, then restart from newly approved files. | Record the interface comparison below, exact arguments and redacted results. Verify no listener, pending worker, test root, grant or companion survives the run. |
| G · 4.2 · all | Repeat the integrated route independently. | Capture commands, exit codes, versions, changed files and candidate hashes, timing bounds, findings and corrections, current OpenSpec status and cleanup. |

## Walk through one replacement

Use the [existing fixture guide](../../../nexus/README.md#check-an-indexed-passage) in a private synthetic parent, outside all selected sources. Use a new lab per run and audience. Preview and authorize only the 21 literal docs files for the first pin. For this walkthrough use the indexed variant of the guide. Pass `--indexed` on both preview and publication. For browser parity use a distinct prebuilt browser catalog selecting only those docs. Never connect the entire Orchid checkout as a workspace root. It contains an excluded file. For W1 to W3 use the separate [source fixture](../../../nexus/tests/source-fixture.mjs) with its own reviewed Git and notes roots. The existing helper stages Git objects directly. A clean working tree is never assumed. In the test harness use [repository.mjs](../../../nexus/tests/repository.mjs) to advance HEAD to B. Keep one unchanged file, replace the marker, remove one selected file and add a different one. Include a same-size edit and a working-only decoy. Repeat with the long CRLF Unicode fixture from [section indexing](../archive/2026-12-22-rg-eval-section-index/verification.md).

Run the following after implementation. Run the Windows block again with `raggard.ps1` on a fresh lab. Stop at each preview. The existing `catalog` prompts accept the newly approved fresh path. The new `sources` forms are proposed. Paths containing spaces are intentional.

~~~powershell
$lab = (Resolve-Path -LiteralPath '../Orchid lab').Path
$old = "$lab/agent catalog.json"
.\raggard.cmd sources --catalog "$old" --json
.\raggard.cmd sources --catalog "$old" --include docs --json
.\raggard.cmd sources --catalog "$old" --withdraw-to "$lab/Retired A"
.\raggard.cmd catalog --repo "$lab/checkout" --include docs --indexed --reuse "$lab/Retired A/agent catalog.json"
node nexus/connect.mjs "$lab/browser catalog.json"
~~~

~~~sh
lab=$(cd '../Orchid lab' && pwd -P) || exit 1
old="$lab/agent catalog.json"
./raggard sources --catalog "$old" --json
./raggard sources --catalog "$old" --include docs --json
./raggard sources --catalog "$old" --withdraw-to "$lab/Retired A"
./raggard catalog --repo "$lab/checkout" --include docs --indexed --reuse "$lab/Retired A/agent catalog.json"
node nexus/connect.mjs "$lab/browser catalog.json"
~~~

1. Confirm HEAD versus historical selection with the full reviewed ID via `--commit`. Use a private terminal for withdrawal confirmation. Verify the old reader refuses further queries. Stop old processes. Skip reuse if verification failed. Leave empty selections withdrawn.
2. Compare the publisher's actual preview with B, including full ID, principal, scope and skipped files. If it differs, cancel and review the new selection. Confirm only a fresh path such as `../Orchid lab/agent B.json`. Use only the default `local-reader` for this walkthrough. Refuse an automated replacement of a different principal. Restart authorized readers explicitly.
3. The last command above opens the independent prebuilt A selection for search and citations only. Stop it before separately reviewing and connecting a browser B selection. For workspace file controls, run the W suite on its own disposable roots, or start a fresh operator session with `workspace --repo PATH --folder PATH` using those same independently approved fixtures. Pair using a fresh code. Tab to Review files, read the warning and preview. Check searchable and proposed rows. Confirm, cancel, refresh, withdraw and retry. Inspect evidence and then close the session. Do not copy operator credentials into agents.

For automation, follow the [two-step withdrawal example](interfaces.md#example-withdrawal) instead of the interactive withdrawal above. Capture the preview JSON without logging it. Require independent operator approval before passing its review value to the same withdrawal request with `--confirm`. Publisher automation must pass the reviewed full `--commit` and fresh `--output` and keep the same selection. Never pipe discovery directly into a write.

## Compare independently authorized clients

For every query row, run `query TERM --catalog FILE --repository --json` on native launchers. Use the [HTTP, Python and MCP calls](interfaces.md) with that same term. Pair a separate browser with an independently approved matching selection. Compare authorized outcomes, including absences.

| Scenario | CLI and paired workspace | REST, Python and MCP | Evidence |
| --- | --- | --- | --- |
| Inspect, preview and manage | Operator command for grants. Workspace controls for paired roots only. | Query-only. No SDK management method. Reject management route, invented tool and unknown fields. | Help, schemas, tool list, denial and unchanged disk. |
| Pin A or B | Search Orchid or Finalmarker and open citation on the same authorized revision. | Query success on all three, initialized stdio and read-only discovery. | Compare to raw Git blob, SHA-256, path, pin, one-based line and half-open UTF-8 bytes. Include both sides of a heading. After replacement query the new marker and verify the removed term is absent. |
| Absent or excluded | Exit 0 on valid miss, UI has no evidence. | Empty claims and evidence, never a fabricated citation. | Use NoSuchIdentifierQWZT99 and Zinnia. |
| Withdraw agent | CLI exit 3. Independent browser remains authorized. | Open HTTP and Python readers return 404. MCP lists zero tools and rejects calls without evidence. | Hold a read before its final authority check and verify refusal. Test malformed scope and invalid HTTP authority separately. |
| Withdraw browser | Clear paired results and block old citations. Agent CLI remains usable. | Other audience continues unchanged. | No shared grant. Verify new confirmation and no stale claims after restart. |

## Commands

Run from the root. Substitute `npm` and `python3` on Unix. Use the installed offline OpenSpec 2.4.1 prefix from [review](review.md) for `openspec`. Inspect test inputs first. No semantic weights, running models or external providers. Preserve 100% line, branch and function thresholds including changed modules.

~~~powershell
# C
node --test nexus/tests/cli.test.mjs nexus/tests/cli-search.test.mjs nexus/tests/query.test.mjs nexus/tests/onboard.test.mjs nexus/tests/index.test.mjs
powershell.exe -NoProfile -File nexus/tests/cli-windows.ps1
pwsh.exe -NoProfile -File nexus/tests/cli-windows.ps1
# W
node --test nexus/tests/sources.test.mjs nexus/tests/connected.test.mjs nexus/tests/workspace.test.mjs
Push-Location nexus
try { node tests/sources-browser.mjs
      node tests/bridge-browser.mjs } finally { Pop-Location }
# P
node --test nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs
npm.cmd --offline --prefix nexus run parity
# G
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
npm.cmd --offline --prefix nexus run browser
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
openspec validate rg-eval-catalog-lifecycle --strict
openspec validate --all --strict
git diff --check
git status -sb
~~~

Check each exit independently and capture the first failure before continuing other independent lanes. Test helper coverage and new guards on the behavior they protect. Run Python client checks if affected. JavaScript ships as source with no separate build. Record other missing tools as blocked. The Go, production, model, Hermes, sandbox provisioning and provider lanes are outside scope.
