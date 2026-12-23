# Local results for rg-eval-section-index

2026-12-22 · Base `18cae986ae0b0c3574a98d80366565fb478f30dd` · Local application evaluation only.

The eight reviewed files matched [review.sha256](../review.sha256) before implementation. SHA-256 `f419b35445e8e402de2da15696751cf645d0b82484627c0e3887d3047f92e717`. Recheck that record by restoring only the task marks to spaces in memory. [inputs.sha256](inputs.sha256) lists the actual candidate bytes, including task status. Run `sha256sum -c openspec/changes/rg-eval-section-index/evidence/inputs.sha256` from the root. The checkpoint ID is the SHA-256 of the manifest itself. The lead integrated the changes and ran verification. See the [plan](todo.md), [decisions](decisions.tsv), [walkthrough](../verification.md) and [task definitions](../tasks.md).

## Demonstration

From the repository root with the locked dependencies and matching Chromium available, run `npm.cmd --offline --prefix nexus run parity` on Windows. The default harness creates synthetic Git checkouts with spaces, previews and explicitly publishes temporary grants and pairs the browser independently. It checks the original evidence journey at `0f078b04f53d11cd9b3250b3fb01dac54f7006b2` and a separate 21-file selection at `bf81d1ba77236c48f41e500ecc6019669952d182`. Look for both `Sections withdraw` and `Sections restart`. No existing catalog or credentials are needed.

The second pin contains 1,001 passages with repeated Unicode, CRLF and two headings in `docs/guide-20.md`. Its raw Git blob has SHA-256 `1164d201cbea121a09cf1161d9d372d86084f6ce6f91145b8dc778ea11df059d`. The harness compares the blob to the original fixture and checks returned excerpts against UTF-8 slices. The heading is on line 332.

| Search | One-based line | Half-open bytes | Excerpt |
| --- | ---: | --- | --- |
| Leftsignal | 331 | [4620, 4631) | Leftsignal. |
| Rightsignal | 333 | [4644, 4656) | Rightsignal. |
| Finalmarker | 1001 | [13993, 14005) | Finalmarker. |

Windows CLI (.cmd and .ps1), REST `POST /eval/v1/query`, Python SDK, real read-only MCP stdio `context_query` and separately paired Chromium agreed. Linux repeated the agent flow through native `./raggard`, REST, Python and MCP. The browser ran on Windows only. A missing term and an excluded-only term yielded no claims or citations. HTTP authorization checks returned 401 and 403. After withdrawal CLI exited 3, HTTP and Python returned 404, MCP returned a tool error and browser evidence cleared. Fresh authorization restored the same hit. Disconnected Python exited 0 in the harness. The browser checks covered focus, keyboard operation, automated accessibility, timeout, cancellation and recovery at 1440, 820 and 390 pixels.

[Wide citation](1440-citation.png) · [Phone citation](390-citation.png) · [Withdrawal](390-withdrawn.png) · [Recovery](390-recovery.png)

## Traceability and behavioral checks

Paths below are relative to `nexus/`. A pre-existing denial that already passed was retained as a regression control. No new permission behavior was needed.

| [Task](../tasks.md) and requirement | Failure or control | Verified result |
| --- | --- | --- |
| 1.1 · A · FR-02, RIH-04 | Real Git ingestion refused 1,001 and the section iterator was missing. | Both cases passed in `tests/onboard.test.mjs` and `tests/sections.test.mjs`. Every offset checked at 999, 1,000 and 1,001. Heading groups of 330, 333 and 2 retained original positions. Inline and over-indented markers stayed in place. |
| 1.2 · B · FR-02, CW-06 | Missing preview summary, unclear units and absent aggregate guidance. | `tests/cli-search.test.mjs` verified human coverage, reuse, cancellation, explicit write and unchanged redirected JSON. All three native launchers accepted 100,000 UTF-16 units and refused 100,001 with exit 2, empty stdout, actionable stderr and neither output file. |
| 2.1 · C · FR-04/08, RIH-05 | Long indexed retrieval initially returned 404 and whole-file materialization hit 422. The first aggregate overrun initially passed. | `tests/index.test.mjs` verified global order, duplicate refill, original offsets, blob slices, aggregate rejection and stopping before a fourth read. `agents/query.mjs` ranks groups using the single corpus. Source sections preserve absolute positions even when ranking groups differ. |
| 2.2 · D · FR-04/08 | The long-file failure obscured a valid miss. Existing invalid-scope, missing-object and withdrawn-grant cases remained refusals. | `tests/query.test.mjs`, `index.test.mjs`, `http.test.mjs` and `mcp.test.mjs` cover empty vs refused, invalid selection, damaged companion, nonwinning object, mid-read withdrawal, deadlines and explicit-ID limits. The shared retrieval fix restored the authorized miss. |
| 2.3 · E · RIH-04/05 | The second section checkpoint failed to raise AbortError. Reused offsets could escape the aggregate count. | `tests/index.test.mjs` verified no output on cancellation, deterministic fresh retry, clean rebuild equivalence, previous pin refusal and refresh with 1 built, 1 reused, 2 removed after edit, deletion and exclusion. Cancellation is cooperative at synchronous checkpoints. No new asynchronous interruption API. |
| 3.1 · F · FR-08, CW-06 | Original short journey and initial final-only check left the section edges untested. | `tests/parity.mjs` now checks all three terms above in both authorization cycles. Original, mixed-source and long-document runs passed. Disposable parity roots removed. |
| 3.2 · G · all above | Native Unix initially lacked compatible tools. One additional Windows preview checkout remained after cleanup failed. | Application checks and independent walkthrough passed. [Cleanup verified](#task-32-closeout). |

## Measurements and review

- In the aggregate ceiling fixture in `tests/index.test.mjs`, publish 50,000 + 50,000 + 28,000 offsets. A single Windows observation timed with `performance.now()` around publication, open and query respectively gave 470 ms, 42 ms and 266 ms. Catalog 701 bytes, companion 1,392,070 bytes. Finalmarker matched line 28,000. Adding one more offset blocked preview, publication with reuse and a supplied oversized snapshot. The fourth-blob sentinel remained unread. These are local observations only.
- Independent scoring probe with 998 single-word fillers and five matching passages across two files gave 1,003 passages and 1,010 terms. For term frequency f and passage length L, the reference was `ln(1004/5.5) × 2.2f / (f + 0.3 + 0.9L/(1010/1003))`. The expected and actual first three excerpts were "orchid orchid gold", "orchid pink", "orchid yellow". The second and third tied ahead of "orchid blue" from the next file. The separate repeated-heading test refilled results after 998 identical hits.
- Retained 128 files, 128 KiB grant, 16 MiB companion, 60 s validation, 3 s and 400,000 bytes per Git command, 100,000 UTF-16 units per file and combined winners, 500 question units, 4 s query, 16 KiB stdio frames, 1,000 shortlisted offsets and three distinct answers. Source groups hold at most 333 passages. The 128,000 aggregate includes reused records. See [design](../design.md) for applicability.
- Engineering and security review caught late aggregate accounting, missing reused coverage and a generic error. The failing sentinel opened four blobs. The corrected run opened three, included reused records and offered safe narrowing guidance. The security recheck found no outstanding product blocker. Architecture review favored the existing v1 snapshot, original offsets and one global ranking pass. No public schema, permission, production gate or application dependency changes.
- Independent regression review ran 12 focused Windows cases and 4,096 deterministic splitter comparisons with no differences. Its missing boundary checks led to the expanded parity run. UX review inspected narrow and wide rendered evidence, focus, withdrawal and recovery. CLI guidance now distinguishes UTF-16 units, aggregate coverage and singular counts. The independent Windows rerun passed all 61 parity cases and confirmed zero remaining parity roots. The lead reviewed correctness and security, then compatibility and maintainability.

## Reproduction and results

Windows used Node 24.14.0, Git 2.53.0.windows.1, Python 3.10.11, Playwright 1.60.0 and Chromium 148.0.7778.96 (build 1223). The first run used `PLAYWRIGHT_BROWSERS_PATH` to point to an existing matching cache. After the approved copy to the default user cache, all 293 files matched by name, size and SHA-256. With the project virtual environment active (Python 3.12.10), the same parity command passed 61 cases without a cache override. OpenSpec 2.4.1 used the offline npm cache with telemetry disabled.

~~~powershell
node --test nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/index.test.mjs nexus/tests/query.test.mjs nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
npm.cmd --offline --prefix nexus test
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus run browser
npm.cmd --offline --prefix nexus run parity
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-section-index --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict
git -c core.autocrlf=false diff --check
git status -sb
~~~

All commands above exited 0. Focused 86/86. Full 327/327 with no skips and 100% of lines, branches and functions under the existing Node unit gate. Parity is an integration harness. Prettier passed. Browser passed desktop, tablet and mobile. Governance 16/16 and 178 requirements mapped to 67 tasks. Strict change and tree validation passed, 29/29. No separate build or type compilation for these JavaScript modules. Python application code and OpenAPI were unchanged.

Ubuntu 24.04 in existing WSL used Python 3.12.3. The default environment had no Node and Git 2.43.0 refused `--no-lazy-fetch`. With explicit permission, staged only temporary test executables under an unprivileged account. Both checks below exited 0. The same twelve targeted behaviors passed. The existing agent-only parity entry point passed both long runs and the original journey. The native shell launcher also passed the separate size-limit checks.

~~~sh
node --test --test-name-pattern='indexed Git accepts|indexed sections prefer|section preview explains|oversized aggregate|catalog help explains|section ranking|combined offset ceiling|first aggregate overrun|long repository queries|section cancellation|long refresh' nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/index.test.mjs nexus/tests/query.test.mjs nexus/tests/cli-search.test.mjs
(cd nexus && PYTHON=python3 node tests/parity.mjs --evidence-agents)
~~~

- [Node 24.14.0 Linux x64](https://nodejs.org/dist/v24.14.0/) archive SHA-256 `41cd79bb7877c81605a9e68ec4c91547774f46a40c67a17e34d7179ef11729df`, binary `e237a2839d0cbdc9a9a2adda1a184afc0f5b20306ffbe923af5686550472d8a8`. Both matched the repository image inventory.
- [Git’s Ubuntu installation guide](https://git-scm.com/install/linux) points to [git-core](https://launchpad.net/~git-core/+archive/ubuntu/ppa). Verified both Noble InRelease signatures, including Launchpad fingerprint `F911AB184317630C59970973E363C90F8F1B6217`, and the Packages.gz digest. Git 2.56.1-0ppa1~ubuntu24.04.1 amd64 package was 7,786,016 bytes, SHA-256 `393c26f55ca46ac58b8bdc193f254c0922ea690a98ebe96b3811295f7a10d754`, binary `08ca4d2ee4d8915e86f1faaa52603752507c57af1d16d451dec9992bc9b6d801`. No package installation. Staging roots were absent on recheck. System Git remained 2.43.0 and Node was absent from the default path.

## Task 3.2 closeout

At revision `f28be323a61b50005e941f2bcc07c5a419c79f6a`, all 40 raw inputs matched the prior manifest (SHA-256 `03253ec7c49adb1f47e83d3a74c6cedd0606ce9f9048710d4bf428f4b9fbc1a3`). The eight reviewed files matched after normalizing only task marks. The application, tests and dependency inputs were unchanged, so the recorded regression and independent walkthrough results still apply.

The parity runs disposed of their grants, local processes and test roots. A separate CLI preview had left a temporary synthetic checkout after EPERM and automatic approval review blocked permanent removal. On 2026-12-22 the lead verified the exact temporary parent, all 26 expected entries, fixture pin and absence of links. The checkout contained no catalog, companion or credentials. The lead moved just that folder to the Windows Recycle Bin using the shell's `MoveHere` operation. A separate check found the original path absent, one recoverable item matching the original name and parent, and zero temporary parity roots. The Recycle Bin was left intact.

Next proposed change is `rg-eval-catalog-lifecycle` for reviewing sources, refresh and withdrawal. See [local roadmap](../roadmap.md). No live model, Hermes, production qualification, release, commit or archive.
