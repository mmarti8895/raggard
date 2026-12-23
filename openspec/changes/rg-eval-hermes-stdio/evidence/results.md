# RG-EVAL-HERMES-STDIO verification

## Latest checkpoint · 2026-12-21

Task 3.2 is **blocked**. [Offline controls and local runtime inspection](3.2/verification.md) found no verified tool-capable destination inside either isolated environment. The operator kept live testing on hold. No Hermes turn, tool event or new grant. The [partial manifest](3.2/inputs.sha256) is for recovery only. Task 3.3 remains blocked.

## Completed discovery · 2026-12-21

Task 3.1 passed on native Windows and WSL Ubuntu. See the [cross-host results and reproduction](3.1/windows/verification.md), [Windows observations](3.1/windows/observations.jsonl) and [candidate hashes](3.1/windows/inputs.sha256). Both registered `mcp__raggard__context_query`. All grants ended. Task 3.2 requires separate approval of the model, local destinations and budget. Task 3.3 depends on verified conversation evidence. No production acceptance.

## Historical WSL discovery checkpoint · 2026-12-21

Task 3.1 remains **BLOCKED on Windows**. [Recovery and WSL discovery](3.1/recheck/verification.md) verified live Hermes negotiation, the alias, tool filtering and cleanup. The [partial checkpoint](3.1/recheck/inputs.sha256) includes the rechecked SDK import change. The approved Windows Sandbox activation returned 3010. Resume Windows P after an operator restart and isolated guest verification. No grant or model authorization carries forward.

## Historical first discovery attempt · 2026-12-21

Task 3.1 is **BLOCKED** at live Hermes discovery. [Host results, controls and replay](3.1/verification.md) and [input hashes](3.1/inputs.sha256) preserve partial evidence only. Windows needs verified OS containment. WSL read back and removed the disposable registration, but loading the connection module requires native Linux psutil. No runtime alias, protocol or tool list was observed. No grant survives. Tasks 3.1 through 3.3 remain open.

## Historical interruption checkpoint · 2026-12-21

Task 2.3 passed on Windows and WSL Ubuntu. See the [interruption and recovery proof](2.3/verification.md) and [input hashes](2.3/inputs.sha256). Tasks 1.1 through 1.3 and 2.1 through 2.3 have verified evidence. All disposable grants ended. The first open criterion is the no-consent stop in 3.1. Real discovery requires a separately authorized, isolated Hermes client and fresh fixture grant on each host. No profile or model authorization carries forward.

## Historical SDK query checkpoint · 2026-12-21

Task 2.2 passed on Windows and WSL Ubuntu. See the [live SDK matrix, review and reproduction](2.2/verification.md) and [integrated input hashes](2.2/inputs.sha256). Tasks 1.1 through 1.3 and 2.1 through 2.2 have verified evidence. The first open criterion is live SDK interruption in 2.3. Fresh authorization for local recovery, withdrawal and new synthetic retry grants is required. No grant survives this run. Tasks 3.1 through 3.3 remain blocked. The offline sections below describe the prior checkpoint and its original permissions.

## Historical offline evidence

The approved [planning inputs](../review.sha256) matched `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b` on base `cc4dd04d3284f550206af38a1326a93bbb9369a3`. Only [tasks](../tasks.md) 1.1 through 1.3 and 2.1 are approved. [Verification commands and scenarios](../verification.md) apply. The lead owns integration, both guides, test changes and task records. Independent reviewers have read-only scope.

### Availability at the offline checkpoint

Task 2.2 is BLOCKED pending fresh narrow fixture authorization and an approved SDK environment on each host. The old grants ended. Tasks 2.3 and 3.1 through 3.3 remain blocked by dependency. Disposable profile use and a local model turn each require their own permission. No production gate changes.

## 1.1 Registration and permissions

PASS for FR-08, FR-09 and SCN-07. Requiring the exact evaluation dependency initially raised `AssertionError: missing offline evaluation dependency` (1). After registration and RTM rendering, the same check passed. Remove the new record and dependency in memory, serialize each parsed JSON file with Python `json.dumps(data, sort_keys=True)` and compare UTF-8 SHA-256 to the pre-edit values. The backlog matched `58277b1b7b1716ee4129442ff469cfb8d4b095dc2030feeeed7ad88f2cb949b6` and dependencies matched `7381815196d4a5e56c257752d129dd70bb3adfb6e577a56f7ac6e68c7b90fe96`. All 66 previous rows and both graphs survived. Only three RTM assignments were added. The two spec deltas use distinct requirement names.

G passed with 16 tests, 178 requirements, 67 tasks and 29 strict items. The independent architect confirmed the graph, all six card 01 input hashes before this edit, the review digests and permissions. The approved offline scope can proceed. The CLI and browser checks use existing samples and test doubles. A real client grant is still required at 2.2.

## 1.2 Query help

PASS for SCN-07 and FR-09. `node --test --test-name-pattern="query help previews" nexus/tests/cli-search.test.mjs` first exited 1. The output ended after the indexed Git usage line and lacked the stdio preview. The same test passed after adding the static example. H passed 32 tests and both PowerShell scripts. Their missing Node diagnostic is an expected PATH control. Running the five CLI test files via `node --test --experimental-test-coverage --test-coverage-include="**/cli-search.mjs" --test-coverage-lines=100 --test-coverage-functions=100 --test-coverage-branches=100 nexus/tests/cli*.test.mjs` passed 55 tests with 100% on each measure. Initial lint flagged the test loop formatting. Prettier, focused rerun, lint and strict validation passed.

From a temporary spaced caller directory with stdin closed, run each absolute launcher (`raggard.cmd`, `pwsh.exe -NoProfile -File .../raggard.ps1`, and WSL Ubuntu 24.04 `raggard`) with the following suffixes. Use the absolute checkout path in place of ROOT. The caller directory stayed empty.

| Suffix | Exit | stdout | stderr |
|---|---:|---|---|
| `query --help` | 0 | Two OS examples, two separate arguments each, tool and recovery text | Empty |
| `query RAGFlow --catalog ROOT/nexus/example.json --source requirements --json` | 0 | One JSON value, three citations | Empty |
| Same query plus `--repository` | 2 | Empty | Selector diagnostic |

The independent regression verifier repeated the Windows controls and WSL help and confirmed the static early return before query or launch. No new permissions.

## 1.3 Workspace guide

PASS for SCN-07. `node --test --test-name-pattern="local documents, selection" nexus/tests/dom.test.mjs` failed with "Missing stdio help". B failed independently because zero keyboard-accessible preview controls were found instead of one. Both exited 1. After adding the disclosure, the focused test, H (32 tests and both PowerShell scripts), B, lint and strict change validation all passed. `npm.cmd --offline --prefix nexus test` passed 315 tests with zero skips and 100% reported line, branch and function coverage.

Playwright 1.60.0 ran Chromium 148.0.7778.96 from the existing shell 1223 cache via process-scoped PLAYWRIGHT_BROWSERS_PATH. The [desktop](1.3/desktop-stdio.png), [tablet](1.3/tablet-stdio.png) and [mobile](1.3/mobile-stdio.png) previews passed at 1440×900, 820×1024 and 390×844. End revealed the lower text on [desktop](1.3/desktop-stdio-recovery.png) and [mobile](1.3/mobile-stdio-recovery.png). Tablet showed the complete panel. The reviewer independently used the keyboard from navigation through dismissal. Enter opened the guide and disclosure. Escape returned visible focus to Help. No preview requests, page errors, horizontal overflow or violations in the selected axe checks. The lead inspected the captures and updated both guides. Screen-reader operation was not tested.

## 2.1 Independent Python example

PASS for the offline FR-08/09 checks. The [example](../../../../nexus/examples/stdio_query.py) uses three local absolute paths and a keyword. The [tests](../../../../nexus/tests/test_stdio_query.py) replace both SDK and clock at their module boundaries. Neither is required to import the example or run the tests. No client connection was attempted. Metadata and source inspection targeted the bundled MCP 2.3.0 API. Neither the default Windows interpreter nor the project virtual environment exposed the SDK.

| Control | Observed before correction | Final result |
|---|---|---|
| Basic CLI, SDK and response controls | The absent script first failed to load. With a minimal unavailable-SDK entry point, 18 assertions failed across 10 tests, including exit 4 instead of a valid hit and no protocol diagnostic. | Hits and misses give one JSON value. Invalid paths stop before launch. SDK absence, cancellation, error and protocol cases are distinct. |
| Import and response limits | Initial coverage was 99% with the import-only branch missed. Five new checks received exit 0 instead of 4 on late, malformed or unexpected data. | Import works without the optional packages. Failed verification suppresses stdout. |
| Review findings | Five additional controls failed. A late listing, an invalid source ID and conflicting boolean/integer values returned 0. A keyword error and a tool failure each returned 3. | All three invalid responses now give 4. Keyword error gives 2 and unknown failure gives 4. The unavailable-source control gives 3. No tool call after expired discovery. |
| Cleanup | A cancelled deadline changed from 110 to 105 on the controlled clock. Late shutdown returned 0. | The cancelled scope keeps its deadline. A late close invalidates the result and exits 4. |

Run `python -I -S -B -m unittest discover -s nexus/tests -p test_stdio_query.py` at the root. Windows Python 3.10.11 and WSL Python 3.12.3 each passed 15 tests. With stdin closed in an empty spaced directory, run the absolute script using `python -I -S -B`. With no arguments or an HTTPS server path both hosts gave usage (2). Three absolute dummy paths ending in `node`, `stdio.mjs` and `absent catalog.json` plus `orchid` gave an unavailable-SDK diagnostic (4). All cases left the directory and stdout empty and emitted one safe stderr line.

U passed 19 Node controls and 39 Python tests. Using coverage.py 7.16.2 with the [specified branch gate](../verification.md#commands-and-gates), the example covered 89 statements and 30 branches, its test covered 135 and 12, and every selected file reached 100%. Ruff initially flagged exception handling and dictionary construction. Mypy flagged a nested test dictionary. Corrected both. Run the project interpreter with `-B -m ruff check`, `-B -m ruff format --check` and `-B -m mypy` on the two Python files above. Ruff 0.17.7 and mypy 1.18.2 passed. A fresh engineering reviewer reran the 15 cases and independently confirmed coverage and all fixes. Native reviewers used the same model family. These results do not verify a live SDK, process cleanup or a Hermes conversation.

## Historical offline checkpoint and original resume conditions

The [input manifest](inputs.sha256) lists both guides, help and tests, example, unchanged lockfile and task records. Its raw SHA-256 is `29f24ca35d98b054c6a28d38e6c8fbf52a091ef1b066ea54f81d8a77a4ca2f08`. The other edits are the four task marks and this evidence directory. The two shared guides now include approved additions. Their current hashes supersede the two guide entries in the earlier [01 manifest](../../rg-eval-evidence-journey/evidence/3.1/inputs.sha256) for workspace comparisons. Keep the earlier manifest intact. The other four inputs and all previous proposal and evidence files are unchanged.

The final H and B replays passed again on Node 24.14.0. OpenSpec 2.4.1 passed strict change and tree checks. The candidate is an offline evaluation checkpoint. A, S1, S2, P, T and full R were NOT RUN under the restricted approval. No install or changes to Hermes profiles. No live grants or model conversations.

The first unverified criterion is task 2.2, real SDK negotiation and a single authorized read-only repository tool on Windows and Linux. The operator must approve a new bounded 21-file synthetic grant per host and identify an already approved MCP SDK environment. Do not infer approval from the existing bundled SDK. After authorization resume with `$openspec-apply-change rg-eval-hermes-stdio`, recheck both manifests and perform the [selection review](../verification.md#preview-and-check-the-selection) before A or S1. Stop before profile use or model transfer.
