# Operator walkthrough and acceptance checks

These are proposed checks for an approved application. Only the planning checks in [the review record](todo.md) ran in Prompt C. Use synthetic data only. Keep separate Windows and Linux results, recording WSL where applicable.

## Preview and check the selection

1. From the Raggard root, read `raggard query --help` using the appropriate launcher below. In the sample Nexus workspace, tab to **Help & shortcuts**, press Enter, find the stdio preview and dismiss it with Escape. Expect a worked example, safe recovery guidance and focus back on Help. This offline guide cannot grant agent access.
2. In a private directory use [the card 01 fixture procedure](../../../nexus/README.md#check-an-indexed-passage). Preview only `docs` on the immutable synthetic revision. Check the full pin, 21 paths, zero skips, purpose, audience and grant lifetime. Exclude `outside.md`. With fresh operator approval save a new agent catalog and its own `.keywords` file. No inherited browser selection. For human verification independently approve a separate browser pair. Never reuse prior test grants.
3. Check the Node executable, trusted checkout and both arguments as absolute paths on the same OS. Keep the two arguments separate, even with spaces. First query the agent catalog. Compare the result against the raw Git blob at the selected pin, even when clients agree.

~~~powershell
.\raggard.cmd query --help
.\raggard.ps1 query orchid --catalog 'C:\Orchid lab\agent catalog.json' --repository --json
~~~

~~~sh
./raggard query --help
./raggard query orchid --catalog '/srv/Orchid lab/agent catalog.json' --repository --json
~~~

Paths are illustrative. Use the approved private locations. The connection preview should show the following values without starting the server.

| Host | Executable | Argument 1 | Argument 2 |
|---|---|---|---|
| Windows | `C:\Program Files\nodejs\node.exe` | `C:\Raggard lab\nexus\stdio.mjs` | `C:\Orchid lab\agent catalog.json` |
| Linux | `/usr/bin/node` | `/srv/Raggard lab/nexus/stdio.mjs` | `/srv/Orchid lab/agent catalog.json` |

## Connect and undo after separate permission

Use an operator-provided disposable environment with no access to the user's normal profile, credentials or private working directories. Verify the effective home and profile through the host isolation controls before starting Hermes. Keep only needed paths and an approved environment. Leave semantic retrieval disabled. No model is needed for stdio. If starting Hermes could perform unapproved setup, downloads or external requests, stop.

Inside that environment only, review this proposed `config.yaml` fragment against the [official MCP guide](https://hermesagent.com/docs/user-guide/features/mcp) and the installed version. Substitute both arguments and the executable from one row. Single-quoted YAML preserves Windows backslashes. Never paste a combined shell command into the executable field.

~~~yaml
mcp_servers:
  raggard:
    command: '/usr/bin/node'
    args: ['/srv/Raggard lab/nexus/stdio.mjs', '/srv/Orchid lab/agent catalog.json']
    tools:
      include: ['context_query']
~~~

Inspect the tool list before allowing a conversation. If the client is missing or incompatible, stop and record the affected host and version. Do not install, loosen constraints or edit a default profile. If the repository option is missing, recheck the approved index and pin. If either is unavailable, repeat selection review. Never guess IDs or silently change retrieval mode.

Use a new session after a configuration change. After every run, including failure, stop the session and confirm the owned Node child exits. Confirm the effective disposable profile and that the run created the entry before using `hermes mcp remove raggard` there. Never remove a pre-existing entry. Check `hermes mcp list` and a fresh tool list inside that environment. Confirm no Raggard entry or tool remains and the ordinary profile was outside the write boundary. End fixture access separately. Removing registration does not revoke a grant. Dispose of owned temporary state under the approved lifecycle. Report incomplete cleanup immediately.

## Test matrix

Use [card 01's matrix](../rg-eval-evidence-journey/verification.md#acceptance-matrix-for-prompt-b) for equivalent CLI, HTTP, Python and paired browser controls. Keep that separate loopback regression out of the stdio setup. For repository input Q use the commands above with Q, POST `{"query":"orchid","scope":"repository"}` with the query substituted to `/eval/v1/query`, call `nexus_eval.query(Q, scope="repository", port=port)`, call MCP with the same object and enter Q in the connected browser. Keep the bearer out of MCP and Nexus. Only local help and the external client expose connection guidance. No HTTP, Python REST or browser profile management.

| Observation | MCP or client expectation | Comparison and evidence |
|---|---|---|
| Initialization | Send initialize, check negotiated 2025-06-18, send initialized, list only `context_query`. Check read-only hint and repository schema. | A mismatched protocol stops before query. No diagnostic text on protocol stdout. No RPC to a model. |
| Hit | `{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"context_query","arguments":{"query":"orchid","scope":"repository"}}}` | CLI 0, HTTP 200, Python and MCP agree on `nexus-eval/1`, lexical route, `complete`, one claim tied to the passage and the verbatim-match warning. Compare MCP text JSON and structured result. Open **Check citation** in independently paired Nexus. |
| Miss | Replace Q with `NoSuchIdentifierQWZT99`, then `zinnia`. Both return `{"status":"insufficient_evidence","answer":"","claims":[],"evidence":[]}` as a subset, with the same no-match warning. | CLI 0, HTTP 200, Python and MCP successful empties. Nexus shows No matches and clears the old hit. No indication of excluded content. Repeat hit. |
| Denial | Replace scope with `"source_ids":["hidden"]`. Expect `isError: true`, generic unavailable text, no structured data. | CLI `--source hidden` exits 3 with empty stdout. HTTP and Python 404. Combining both selectors gives CLI 2, HTTP and Python 422 and a tool error. Browser has no agent ID selector. Use the raw control when the SDK rejects locally. |
| Withdraw | After a hit withdraw only the disposable agent pair. Test live list and call, then reconnect with the withdrawn path. | Empty live list, call refused, startup cannot yield evidence. CLI 3 and HTTP and Python 404. Authorized browser citation still works. Require new approval to recover. |
| Interruption | Hold a request at a controlled boundary. Independently cancel, expire the wait and close the child transport. Deliver a late test reply to the deterministic client control. | Assert distinct outcomes, no old data, exit of owned child and safe retry after revalidation. Browser Stop, timeout and offline controls remain separate. Local CLI help works with Hermes absent. |
| No permission | Omit grant, profile consent or model approval in turn. | Observe that the corresponding operation never starts. A model refusal does not disable ordinary local retrieval. |

The comparison target is `docs/guide-20.md`, line 2, bytes [11,25) of `Résumé.\r\nOrchid blooms.`, SHA-256 `612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2`. Check the actual commit against the preview. The standalone example pin `b072a0976c97f8f3de2cd540290a2022ac79a0f1` differs from the parity suite pin `0f078b04f53d11cd9b3250b3fb01dac54f7006b2`. Never compare across histories or infer current HEAD.

For each host, S1, S2, P and T use one recorded standalone pin and identical allowed paths with fresh audience-specific approvals. Compare the example and each real tool event against the same-pin raw blob and CLI query. A is an independent regression with its own history. An A result cannot fill an S or T row.

### External example contract

The Python example accepts three absolute path arguments followed by one keyword query. It sends only the repository selector. On success or miss, emit one UTF-8 `nexus-eval/1` JSON result to stdout, leave stderr empty and exit 0. Errors produce empty stdout and one safe diagnostic on stderr. Use exit 2 for invalid arguments, 3 for a refused selection and 4 for a missing SDK, incompatible negotiation, unverified response, timeout or disconnect. Use 130 for explicit interruption. Give distinct stage and recovery text without echoing paths or payloads. No interactive prompts or automatic retries. Test hidden IDs and malformed selectors through the integration controls without adding flags to this example.

## Commands and gates

Run from the repository root with offline dependencies. Use `npm.cmd` on Windows. Commands for the example and its new tests are proposed. Use a trusted, already approved Python interpreter for S1 and S2. Use the isolated client executable for P and T only after their respective permissions.

- **G**. When registering the approved component, run `python -B -X utf8 scripts/verify_planning.py --render-rtm` and inspect the mapping. Run `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox`, `python -I -B scripts/sandbox.py`, the two strict checks below, `git diff --check` and `git status -sb`.
- **H**. Run `node --test nexus/tests/cli-search.test.mjs nexus/tests/dom.test.mjs`. Repeat query help with closed stdin from a spaced caller directory on both Windows launchers and Linux. Expect exit 0, no stderr and no side effects. Keep the valid JSON hit and invalid selector controls. Run both `powershell.exe -NoProfile -File nexus/tests/cli-windows.ps1` and its `pwsh.exe` equivalent.
- **B**. Run `npm --prefix nexus run browser` with Playwright 1.60.0 and matching Chromium shell 1223. Check 1440×900, 820×1024 and 390×844. Verify labels, tab order, visible focus and return, Enter, Escape, contrast, overflow, status cues, axe, page errors and unexpected requests. Inspect redacted screenshots. Do not infer screen-reader acceptance.
- **U**. Run `node --test nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs` and the Python coverage gate below. Exercise deterministic doubles before live runs. Any new executable helper excluded by discovery needs its own 100% coverage check.
- **A**. Run `npm --prefix nexus run parity -- --evidence-agents` on each host and `npm --prefix nexus run parity` with the approved browser. Inspect actual frame, launcher and citation comparisons.
- **S1**. Proposed example invocation on Linux is `python3 /srv/Example/stdio_query.py /usr/bin/node '/srv/Raggard lab/nexus/stdio.mjs' '/srv/Orchid lab/agent catalog.json' orchid`. On Windows use `python 'C:\Example\stdio_query.py' 'C:\Program Files\nodejs\node.exe' 'C:\Raggard lab\nexus\stdio.mjs' 'C:\Orchid lab\agent catalog.json' orchid`. Run from outside the checkout. Before starting the example, inspect the selected interpreter's package metadata with `python -B -c "from importlib.metadata import version; print(version('mcp'))"`. Require real SDK initialization, listing and query. From the root run the proposed `python -B nexus/tests/stdio_client_integration.py --case query` for discovery, hit, misses and refusals using the same reviewed fixture. Supply the absolute Node, server and disposable agent catalog paths as three additional positional arguments in that order for both integration cases. Keep this file out of automatic unit discovery.
- **S2**. Run `python -B nexus/tests/stdio_client_integration.py --case recovery` with the three reviewed paths to exercise cancellation, deadline, disconnect, withdrawal and fresh retry. Both cases take an explicit approved selection in a private test environment, refuse missing inputs and return zero only on verified success.
- **P**. Confirm the isolated client's `hermes --version`, `hermes mcp --help` and effective SDK. Use `hermes mcp test raggard` then inspect the tools in a fresh isolated session. Expect only the selected server tool, normally displayed as `mcp_raggard_context_query`. Record the actual mapping and protocol from safe diagnostics. Unknown names or missing evidence stop the affected check.
- **T**. With explicit approval for the local model and destination, use `hermes chat` in the isolated environment. Ask for a repository keyword lookup of orchid using the Raggard tool and a citation. Check a real tool-call event and its matching returned payload against the blob before accepting the answer. Repeat the miss, refused read and interruption controls from the matrix. If the client cannot expose the result safely, record the gap. Discovery, imitation and answer text do not pass. Repeat removal checks after each run.
- **R**. Repeat H, B, U, A, S1, S2, P and T within valid approvals. Run `npm --prefix nexus run lint` and `npm --prefix nexus test`. Require 100% Node lines, functions and branches. From `nexus`, set an isolated coverage file, run `python -B -m coverage run --branch -m unittest discover -s tests -p "test_*.py"` and `python -B -m coverage report --include="*nexus_eval.py,*python_symbols.py,*stdio_query.py" --fail-under=100`. Check each module is present. From the root in the [approved Python environment](../../../docs/phase0/VERIFICATION_MATRIX.md), run `python -B -m ruff check`, `python -B -m ruff format --check` and `python -B -m mypy` each with `nexus/examples/stdio_query.py nexus/tests/test_stdio_query.py nexus/tests/stdio_client_integration.py` as arguments. Recheck documentation links. No OpenAPI change is planned.

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$env:DO_NOT_TRACK='1'
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-hermes-stdio --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict
~~~

For the new client harness use a 20 s startup bound, 10 s per tool wait, 5 s cleanup and one manual retry after correction. Bound each authorized conversation to one synthetic request at a time and 90 s per attempt. Never relax the server limits. Use controlled clocks and synchronization in unit tests. On timeout, fail the attempt and verify cleanup.

Save evidence per row and host with candidate hashes, environment, fixture and audience, approved limits, command, actual exit, red and green observations, side effects, reviewer and cleanup. Use PASS, FAIL, BLOCKED, NOT RUN or justified N/A. Record only synthetic field comparisons and redacted diagnostics. Keep the first unmet criterion, owner and exact resume step visible. No paid calls or live user data.
