# Local database journey

RG-DEV-LOCAL 1.4 · 20 December 2026 · FR-01 through FR-04, FR-08, FR-09, CW-06 through CW-08 and CORE-017.

## Reproduce on the prepared machine

Use PowerShell 7, Node 24, the locked Nexus packages, Chromium, Git and Python. Follow the [database preflight](../../../../docs/phase0/local-storage/README.md), [Potion pins](../../../../docs/adr/0012-nexus-local-embeddings.md) and [offline model procedure](../../../../nexus/README.md#offline-generator-check). Set `RAGGARD_TEST_RUNTIME` to the verified Linux directory containing the generator. Run from the repository root.

```powershell
node --test database/tests/journey.test.mjs
if ($LASTEXITCODE) { throw 'Database check failed' }
Set-Location nexus
$env:RAGGARD_RETRIEVAL = 'hybrid'
node tests/journey-browser.mjs --database --quick --before
if ($LASTEXITCODE) { throw 'Live revocation check failed' }
node tests/journey-browser.mjs --database --quick
if ($LASTEXITCODE) { throw 'Hybrid journey failed' }
foreach ($mode in 'vector','lexical') {
    $env:RAGGARD_RETRIEVAL = $mode
    node tests/journey-browser.mjs --database --quick --desktop
    if ($LASTEXITCODE) { throw "Journey failed for $mode" }
}
```

Save captures from `nexus/screenshots/journey` between commands. The driver overwrites files of the same name. The before run tests revocation between review and generation. The full run verifies both turns, Stop, offline Retry, citations and independent withdrawals. Quick mode omits four extra desktop repetitions. Omit `--database` to use the ordinary session-only fixture. Manual mode cannot use the synthetic database.

## What the profile connects

The [launcher](../../../../database/tests/session.mjs) checks the pinned isolation procedure and original inputs before and after a run. It starts the [existing cluster harness](../../../../database/tests/projection.py) inside the private WSL namespaces. The [publisher](../../../../database/tests/session.py) accepts just the three fixed synthetic files and a single approved refresh. Its command channel is an inherited pipe. It has no TCP endpoint or database URL option.

[Workspace retrieval](../../../../nexus/tests/journey-lab.mjs) ranks with Nexus. The database projection always encodes the synthetic passages with Potion. Keyword ranking does not use embeddings. Each read joins current grants and matching evidence in one PostgreSQL statement under the corresponding read-only login. The [private adapter](../../../../database/tests/dispatch.py) requires every selected source, rebuilds its exact bytes, validates the requested excerpts with `release_batch` and rejects a missing or stale grant even on an empty hit list. The workspace checks the original files again. [Agent retrieval](../../../../nexus/tests/journey-agents.mjs) also rechecks the independent catalog before returning. Neither client supplies a database principal. The browser never receives an agent token.

| Steps | What the driver checks |
| --- | --- |
| 1–3 | Start locally, initialize PostgreSQL 16.16 and pgvector 0.8.7, and load the pinned Qwen2.5 0.5B model in a separate loopback-only namespace. Both readers initially see no grants. |
| 4–6 | Create a temporary Git repository and notes directory. Pin the Git commit. Pair the browser and preview both roots. Publish only on the confirmed batch. |
| 7–8 | The operator fixture configures `.gitignore` and personal masking through the existing policy module before writing the safe import. Search returns [Contact \[email\]](evidence/database/desktop-masked.png). Two separate raw private files, one ignored file and the ignore rules stay out of the index. Three sources enter the projection. |
| 9 | Use the same search text on each interface within a mode. Check both line numbers, source digests, exact bytes, paths and text. Verify keywords miss the synonym and the semantic modes find it. |
| 10–14 | Ask about Gitlast and Orchid. Check the reviewed request against what Qwen received, open both citations and ask a follow-up with the disclosed prior answer. The Git excerpt starts at byte 14 and ends before 40. The notes excerpt spans bytes 14 through 36. Each is on line 2. The preview accounts for 2,048 tokens including a 32-token reply reserve. |
| 15 | The semantic runs edit the vehicle note, reject its stale citation, reuse two files, publish revision 2 and check the new citation for Car. This happens before chat to exercise the refreshed snapshot throughout both turns. |
| 16–17 | Withdraw the notes grant in SQL, reject a previously working browser citation, then withdraw in the UI. The independent agent pair still works. Revoke its SQL grant, verify denial with the unchanged catalog and again after narrowing the catalog. The retained Git result remains accessible. |
| 18 | Compare browser evidence with the real HTTP endpoint, MCP initialization and tool frames over in-process streams, Python client and CLI. Test retrieval parity only. Agent grants do not authorize model chat. |

The connected importer rejects raw private files. The mask is applied by the synthetic operator before import. Browser checkbox behavior is separately exercised by `npm run browser`. The existing [transport baseline](../2026-12-20-rg-p0-mixed-retrieval/verification.md) covers a separate MCP stdio process. SQL controls disclosure here. See the [separate vector comparison](../../../../docs/phase0/local-storage/README.md#compare-pgvector-and-the-local-workspace) for database ranking. Results do not qualify a production identity provider, persistent user data, hosted inference, model accuracy or a deployment.

## Live results

On the approved Windows and Ubuntu 24.04 WSL host, Chromium checked keyboard focus, horizontal overflow, request origins and the configured axe WCAG A/AA rules. Hybrid runs returned both correct quotes at 1440×900, 820×1024 and 390×844. Each used 79 input and 19 output tokens on the initial turn and 109 input and 19 output tokens on the follow-up. The estimate for the initial turn was an upper bound of 380 input tokens. Each run completed 59 lab commands plus shutdown. [Desktop vector](evidence/database/vector.png) used 80 + 19 and 110 + 19 tokens with 59 commands. [Desktop keyword](evidence/database/lexical.png) used 79 + 19 and 109 + 19 with 56 commands. All five checked the same two source identities against each client's evidence, verified independent denial and reaped the database.

| Layout | Before dispatch | Answer and checked citation | Revoked before Ask |
| --- | --- | --- | --- |
| Desktop | [Preview](evidence/database/desktop-before.png) | [Answer](evidence/database/desktop-checked.png) | [Denied](evidence/database/desktop-denied.png) |
| Tablet | [Preview](evidence/database/tablet-before.png) | [Answer](evidence/database/tablet-checked.png) | [Denied](evidence/database/tablet-denied.png) |
| Phone | [Preview](evidence/database/phone-before.png) | [Answer](evidence/database/phone-checked.png) | [Denied](evidence/database/phone-denied.png) |

Each of the three live revocation checks returned HTTP 409 after Preview with Qwen available. No prompt reached the generator. The browser removed the reviewed request and earlier search results, then the database shut down after 13 operations. These checks include the cross-view fix at 1b14903. The integrated driver is at 7039ed1.

Independent Codex review asked for the same search input on all interfaces, deadline enforcement across the full handoff, exclusion of manual lab sessions and revocation with the generator still available. A second pass found stale excerpts after a chat conflict. Two regression tests reproduced this in both directions before the fix. The workspace now clears both views on a source conflict, aborts pending requests and ignores late responses. The reviewer checked the correction. [File withdrawal](evidence/database/desktop-withdrawn.png) also removed the old answer. An earlier run invalidated by a launcher edit during postflight was discarded.

## Regression checks

From the repository root, with the same tooling as the [private contract checks](../../rg-p0-foundation/export.md):

~~~powershell
$env:PYTHONPATH = 'src;database/tests'
$env:MYPYPATH = $env:PYTHONPATH
$env:COVERAGE_FILE = "$env:TEMP/rg-journey.coverage"
uvx --offline coverage run --branch -m unittest discover -s database/tests
uvx --offline coverage report -m --fail-under=100 database/tests/session.py database/tests/dispatch.py database/tests/lab.py database/tests/test*.py
uvx --offline coverage run --branch -m unittest discover -s tests/contracts
uvx --offline coverage report -m --fail-under=100
uvx --offline ruff check database/tests src/raggard/contracts tests/contracts
uvx --offline ruff format --check database/tests src/raggard/contracts tests/contracts
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg-journey-mypy" --explicit-package-bases --check-untyped-defs --platform linux database/tests src/raggard/contracts tests/contracts
node --test --experimental-test-coverage --test-coverage-include='database/tests/session.mjs' --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 database/tests/journey.test.mjs
pwsh -NoProfile -File database/tests/verify.ps1
pwsh -NoProfile -File database/tests/verify.ps1 -CompareVectors
npm --prefix nexus test
npm --prefix nexus run lint
npm --prefix nexus run browser
npm --prefix nexus run parity -- --semantic
~~~

- Database unit tests passed 14/14, covering 260 statements and 48 branches. The 22 contract tests covered 500 statements and 110 branches. Both measured sets reached 100%. Ruff and Linux-targeted mypy passed on 14 files.
- The real database startup test denied both readers and covered 100% of the Node session launcher. The WSL-only projection harness ran through the live commands separately. Recovery passed seven groups and vector comparison passed 12 cases. Three server stops were confirmed across those two regressions. The updated recovery child digest is `57036db54fafc61a9e132a8d51967fa0de4e78701670f02bb101db8e32c1c930`.
- Nexus passed 249/249 tests with 100% lines, branches and functions in the configured suite. Prettier, three static browser layouts and the semantic parity suite passed. Browser drivers run separately from unit coverage. Nexus has no separate build or type-check command.
