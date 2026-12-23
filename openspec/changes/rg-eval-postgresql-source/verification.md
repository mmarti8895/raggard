# Verify the PostgreSQL source journey

## Reproduce the synthetic oracle

Use synthetic red and blue tenants with distinct approved identities and the same native key 102. A forbidden blue row and an unselected field contain unique sentinels. Present only the following red key and note arrays in numeric order. Seed the test independently of the code under test. Keep keys internal. Omit hidden fields from every message and image.

~~~json
[["101","Cedar"],["102","Café. Orchid."],["103","Fern"]]
~~~
~~~json
[["101","Cedar"],["102","Café. Violet."],["104","Mint"]]
~~~

Use native JS JSON.stringify on these arrays, UTF-8 without a trailing newline. Independent SHA-256 fixture checksums are `31422bb147b5879e5c676ad6990ab754d6edc9107bc538a1a0fd29cb422e3b62` and `c559d044e7a726653a4eefef7af6a3d19e3019078dba1d2a2b330b3981b03acd`. They check example bytes only. Live evidence additionally binds authority and type information. Compare the expected record set to an independent fixture manifest without calling application hashing or ranking code. Inspect field bytes [7,14) independently. Count is three for both. Test empty and unauthorized observations separately. Include a second permitted projection and cross-field ties.

## Bound the experiments

Retain 900 s paired lifetime, 5 s launcher listen, 5 s headers, 10 s request, 4096 request bytes, one active data operation, at most 5 s for query, citation and count and 9 s for other work. Share one deadline across admission, all observations, indexing, response and cleanup. Reserve cleanup time up front. Bound every connection and command by remaining time. Use the existing projection test ceilings of 5 s statement, 2 s lock and 5 s idle in transaction as outer maxima. Use lower applicable limits throughout. No automatic retry. Preserve engine ceilings of 20 documents, 100,000 characters, 1,000 passages, 500 query characters and three returned hits. Count indexed fields against the document ceiling and enforce aggregate limits before ranking.

For deterministic boundary tests use a four-row ceiling plus one overflow sentinel, two rows per preview page, three disclosed sample rows in total, two text fields, 256 UTF-8 bytes per field, 1 KiB total field bytes, 16 KiB per response or worker frame, four discovery choices, 64 ordinary operation IDs, one worker, one connection and a reserved final second for cleanup. Exercise below, at and above each cap, including escaped JSON size, cumulative samples and exhausted registry. Use stricter injected profiles to isolate frame and aggregate failures. Exercise engine ceilings directly where profile caps mask them. A page or retry needs a new admission and cannot renew any session budget. Restrict the page handle to the current review. Stop probing once the first overflow is detected. Use virtual time and held completions for unit tests. Measure elapsed time, peak resident memory, bytes, connections, cancellation and disposal separately on representative and maximum cases. Compare unchanged file workflows on the same host before and after. No benchmark or security claim from these test values. Live limits also need representative evidence and approved finite profile ceilings for memory, CPU, I/O, ACL age, metadata, queue, operation and cleanup. Missing limits block dispatch.

## Link acceptance to independent review

Start each behavior with the listed failing assertion and record the intended failure. Make the smallest change, replay green and inspect the actual interface. Each task also requires G and independent review of its diff and evidence. Offline rows exercise doubles for the database only. No offline result satisfies a live requirement.

| Task and requirement | First failing case and expected proof after repair | Run | Reviewer |
|---|---|---|---|
| 1.1 PG01,10 | New option absent. Check all launcher help, exit codes, spaces, noninteractive denial, clean startup and no secret echo. | U P | Engineering |
| 1.2 PG01,09 | Foreign cookie, wrong Origin or Host, bad CSRF, duplicate escaped key, trailing JSON, encoding or byte excess. Assert zero dispatch and unchanged legacy responses. | U | Security |
| 1.3 PG02,03 | Unapproved profile, destination, SQL or column reaches reader. Compare dispatch counters, filtered metadata, role and audit refusals and empty choices. | U | Database |
| 2.1 PG03,04 | Sample-only permission, excessive page, forged review, key collision or audit loss. Inspect worker frames, admission order, single publication and no unsampled payload. | U | Security |
| 2.2 PG05 | Same key across tenants, multibyte text, unsafe markup, changed nonwinner, hidden sentinel. Compare row and slice, empty hits, scores, order, counts and safe traces before and after excluded edits. | U | Engineering |
| 2.3 PG06 | Match count confused with visible count. Verify full, empty, unauthorized and invalidated calculation bindings. | U | Database |
| 2.4 PG07 | Equal-size edit, deletion, addition, identical replacement, duplicate or lost key, changed schema or ACL. Verify 1/1/1/1 diff, reuse counters, no old handles and zero partial publication. | U | Architecture |
| 2.5 PG08 | Abort at each await, deadline, interrupt, corrupt UTF-8, zero or multiple frames, unsuccessful exit or missing rollback. Verify quarantine, no late release and clean manual retry. | U | Engineering |
| 2.6 PG09 | Withdraw before first preview completes, between final check and release, on expiry, during lost response or audit outage. Assert denial precedes cleanup, safe status and no resurrection. | U | Security |
| 2.7 PG01–10 | Busy control swallows withdrawal, old evidence remains in hidden DOM or file citation renderer runs. Inspect actual paired network, focus, text and screenshots. | U B | UX |
| 2.8 PG10 | Browser scope affects a separate grant. Compare native launchers and transport replies before, during and after withdrawal. | B P G | Regression |
| 3.1 PG01–04 | A real reader could resolve ambient settings, expose secrets, bypass RLS, access base tables or dispatch an unapproved statement. Verify effective privileges, isolation, admission and bounded frames. | U W L | Database and security |
| 3.2 PG03–09 | Block a real statement, mutate a nonwinner via separate fixture owner, rotate policy and revoke mid-flight. Verify cancellation, rollback, denial and independent absence of sessions, locks and orphan workers. | L W | Database and architecture |
| 3.3 PG01–10 | Run the entire journey with the approved live fixture, fresh observers and audiences. Reconcile every scenario and gate with redacted proof. | B P G W L | UX and regression |

Trace PG01–04 to FR-06, RIH-01/02/03, SCN-06 and nexus-cw-bridge. PG05–07 cover RIH-04/05, scoped evidence and the existing privacy, budget and retrieval boundaries. PG08–10 cover RIH-06, SCN-06, nexus-cw-sources, nexus-cw-journey and CW-08. The production two-node reuse scenario, persistent registry, complete connector families, schedules, vector quality and Phase 0 acceptance remain outstanding outside this evaluation.

## Run the applicable checks

From repository root with existing tools. New postgres files below are proposed D targets. Run them as introduced. Never silently omit a missing target. Log each exit separately. Use the same tests with npm and python3 on Unix. No install, network provisioning or dependency fallback.

~~~powershell
# U
node --test nexus/tests/postgres.test.mjs nexus/tests/cli-workspace.test.mjs
node --test nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs nexus/tests/connected.test.mjs nexus/tests/workspace.test.mjs
# B
node nexus/tests/postgres-browser.mjs
npm.cmd --offline --prefix nexus run browser
# P
.\raggard.cmd workspace --help
.\raggard.ps1 workspace --help
.\raggard.cmd query RAGFlow --catalog nexus/example.json --source requirements --json
.\raggard.cmd query '`NoSuchIdentifierQWZT99`' --catalog nexus/example.json --source engine --json
node --test nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs nexus/tests/sources.test.mjs
Push-Location nexus
try {
  python -B -m unittest discover -s tests -p test_nexus_eval.py
  node tests/collection-browser.mjs
  node tests/sources-browser.mjs
  node tests/bridge-browser.mjs
} finally { Pop-Location }
npm.cmd --offline --prefix nexus run parity
# G
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
git diff --check
git status -sb
~~~

For G also run the verified LF planning self-test from [the prerequisite review](../rg-eval-folder-collection/review.md#planning-integrity), current required repository checks and both strict commands in [review](review.md). Preserve 100% Nexus line, branch and function coverage, formatting, lock and cache checks. No separate JS build exists. For P run the equivalent native Unix launcher from a path with spaces and `PYTHON=python3 npm --offline --prefix nexus run parity -- --evidence-agents` for Unix transport evidence. Keep the full Chromium run separate. Verify help and legacy JSON outcomes as well as the new branch. Compare actual CLI, HTTP, initialized MCP stdio and Python results for an independently permitted Git hit, exact miss and unknown source. Use the payload mapping in [interfaces](interfaces.md). Include a database-only unique sentinel missing in the file catalog. No management tools or new grants appear. Compare the independent browser and agent process grants, citations and original file bytes.

For B start the real paired workspace from tests/postgres-browser.mjs with an explicitly injected reader and policy double. Enter through the same session and UI as the live branch. Exercise the normal launcher separately and prove the test double cannot be selected from CLI, request or environment. In the live run use the approved launcher without injection. Use the pinned Playwright Chromium and axe. At 1440×900, 820×1024 and 390×844 test both themes, keyboard and pointer, zoom to 200%, focus return, labels, status announcements, non-color cues, contrast and clipping. A first-time reviewer must ask the sample question and reach its citation without coaching. Record failed steps, before and after captures, correction and replay. Verify empty, busy, blocked, offline, timeout, unconfirmed and recovery states. Inspect requests, logs, DOM, browser storage, page restoration, another tab and expired sessions for stale samples and synthetic secret sentinels. Check unchanged static offline isolation. Record actual accessibility testing limits.

## Require separate live proof

Only after gates A and L in review.md, add the following W worker and L integration checks under the approved profile. The live harness must refuse absent, unexpected or shared targets without connecting. Supply its approved identity through the designated trusted test runner. Never copy a credential into a command.

~~~powershell
python -m ruff check nexus/postgres_worker.py nexus/tests/test_postgres_worker.py
python -m ruff format --check nexus/postgres_worker.py nexus/tests/test_postgres_worker.py
python -m mypy nexus/postgres_worker.py nexus/tests/test_postgres_worker.py
python -B -m coverage run --branch --include="*/nexus/postgres_worker.py" -m unittest discover -s nexus/tests -p test_postgres_worker.py
python -m coverage report --fail-under=100
python -B -m unittest discover -s evaluation/dependencies/cache_exclusion
node nexus/tests/postgres-live.mjs
~~~

Use isolated coverage output and verify the exact worker appears with all lines, functions and branches exercised. Confirm the worker is imported by the unit harness and coverage resolves the include pattern. Never accept an empty report. Recheck actual approved driver and native dependencies, parser, search path, verified peer and read-only transaction settings. Inspect role grants independently including PUBLIC, policy and view ownership. Verify unsafe requests are denied before dispatch. Use a separate approved fixture controller for changes. The reader never writes or attempts destructive SQL. No safety exception for a failed test. Prove no ambient auth or undeclared destinations. Inspect the server independently after timeout, interruption, normal close and restart. Repeat B through the actual supported live client and document platform limits. Do not claim a Windows database transport based on browser or launcher tests.

Record task IDs, reviewed baseline, changed input manifest, source revision, versions, synthetic grants, commands, observed failures, exit codes, limits, counts, redacted screenshots, reviewer findings, resolutions, cleanup and next action under this change's evidence directory. Capture actual effects beyond exit status. Keep the review seal intact. Record blocked or unrun cases explicitly. Never retain raw secrets, profiles, query logs or source rows in diagnostics.
