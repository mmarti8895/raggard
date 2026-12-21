# Task 2.3 · Interrupt and recover a local MCP read

2026-12-21 · RG-EVAL-HERMES-STDIO · FR-09 and SCN-07. The lead owns the [integration harness](../../../../../nexus/tests/stdio_client_integration.py), [offline controls](../../../../../nexus/tests/test_stdio_client_integration.py), guide and task records. Native reviewers worked independently. The server, example, public APIs, index format, security controls and production dependencies are unchanged.

## Scope and inputs

At Git base `9425d422ee45b8508e0dfc964adf2f70f5dbba2a` the seven [planning files](../../review.sha256) reproduced SHA-256 `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b` with task markers normalized in memory. The [2.2 manifest](../2.2/inputs.sha256) hashed to `72160d14c032c555a5f5d36905a73d7261894f2f23559252c14e0bf1f447d1b9`. All 31 working-tree file hashes matched before edits, including uncommitted work. The [new manifest](inputs.sha256) supersedes the two Python test files, Nexus guide, task checklist, results index, status and backlog entries. Compare raw bytes before Git line-ending conversion. Prior evidence remains historical.

The [plan](todo.md) separates fixture authority from the SDK session. Each S2 run used two newly approved temporary Git checkouts. Both previews had exactly `docs/guide-00.md` through `docs/guide-20.md`, no skips, commit `b072a0976c97f8f3de2cd540290a2022ac79a0f1` and no outside file. The second pair was staged independently before withdrawal, then revalidated before the explicit retry. Different repository paths produced different catalog and index bytes. The client never created a grant or restored the old path.

## Observed results

| Check | Windows x64 | Ubuntu 24.04 on WSL |
|---|---|---|
| Native Python, Node, Git | 3.13.14, 24.14.0, 2.53.0.windows.1 | 3.12.3, 24.14.0, 2.56.1 |
| MCP SDK and mcp-types, AnyIO, Pydantic | 2.3.0, 4.16.0, 2.14.4 | Same |
| S1 query regression | Exit 0, protocol 2025-06-18 | Same |
| S2 cancellation and expired wait | Both pending calls cancelled, late replies discarded, both ping barriers passed | Same |
| S2 independent disconnect | Connection closed, child exit 0 | Same |
| Live withdrawal | Empty tool list and generic refusal without structured data | Same |
| Reconnect to original path | Initialization refused, nonzero child exit | Same |
| New grant | Fresh negotiation, same exact citation, exit 0 | Same |
| Overall S2 | Exit 0, six child exits, empty stderr | Same |
| Agent parity | 46 cases | 46 cases |
| Browser parity | 49 total cases with Chromium | Windows browser run only |

**Interruption.** The real SDK's stdio transport started the unmodified server. A test-only wrapper captured the returned process handle. A one-shot receive gate held the actual successful tool frame after transport receipt and before SDK dispatch. It checked the plain text block and structured result against the CLI. The outstanding client task had to be pending and the server alive. One session explicitly cancelled the task. The next expired an asyncio wait at that boundary with a zero remaining deadline, requiring TimeoutError and a cancelled task. Each released the late reply only after cancellation. A real ping traversed the same dispatcher afterward. No interrupted task returned evidence. These are client-side interruptions. The server does not acknowledge cancellation or promise to interrupt an engine computation.

**Disconnect.** A third session closed only its own child's stdin with the request pending. The gate discarded the held response and awaited actual transport EOF. The SDK had to report MCP connection closed (-32000) with no data. The server terminated normally. No forced kill or process search was needed to terminate it. Cleanup was bounded from the first close through SDK teardown. No claim about a hung process requiring force.

**Withdrawal and recovery.** The fourth session negotiated and verified a hit before withdrawing the selected pair. The test compared file identity, size bounds, link count and digests before removal. It removed the disposable catalog first, then its companion. A fresh list had no tools, cursor or extra data. Calling the previously listed tool returned only `Source unavailable.` as an error. The fifth session required a real spawn, connection closed during initialization and a nonzero exit. A timeout or unrelated exception fails this control. The sixth session used a separate path after rechecking both Git and CLI. The original paths remained absent. Independent CLI checks saw exit 3 and empty stdout on the old path, exit 0 on the fresh path. The retry pair stayed byte-identical until disposal.

Both hits matched the 25-byte Git blob for `docs/guide-20.md`, line 2, UTF-8 [11,25), SHA-256 `612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2`. One claim linked e1 to `Orchid blooms.` with the lexical warning. No result from a cancelled or disconnected call was substituted.

## Replay in a newly authorized disposable environment

1. Use the [tested SDK setup and isolation procedure](../2.2/verification.md#reproduce-under-fresh-permission). The Windows environment combined installed Python 3.13 native libraries with the existing SDK. WSL used native Linux libraries with the same bundle's platform-independent modules. Keep each home, application data and temporary storage private. On Windows direct SystemDrive and ProgramData to temporary storage too. Only allow trusted local executables and the minimum system variables. Disable Git prompts, external configuration, providers, telemetry and semantic retrieval. Check SDK provenance and versions before running. No package install or Hermes invocation is needed.
2. Prepare the [standalone example](../../../../../nexus/README.md#check-an-indexed-passage) twice in separate private parents. Review each immutable pin and all paths before independently approving each agent catalog. Save each as `agent catalog.json` beside its own `checkout` with its own .keywords file. Do not authorize a browser pair for S2. Use an absolute spaced Node executable and a trusted spaced copy of the unmodified Nexus server with its modules. On Linux a private spaced symlink to Node suffices.
3. Set PY to the compatible isolated SDK interpreter. Set NODE, SERVER, FIRST and RETRY to the four reviewed absolute paths. Run from the project root. **Recovery removes FIRST and FIRST.keywords.** Use only the two disposable agent grants. The two opt-ins below are test inputs, never permission to use any other files.

~~~sh
"$PY" -B nexus/tests/stdio_client_integration.py --case query "$NODE" "$SERVER" "$FIRST" || exit 1
RAGGARD_S2_WITHDRAW="$FIRST" RAGGARD_S2_RETRY="$RETRY" \
  "$PY" -B nexus/tests/stdio_client_integration.py --case recovery "$NODE" "$SERVER" "$FIRST"
~~~

~~~powershell
& $PY -B nexus/tests/stdio_client_integration.py --case query $NODE $SERVER $FIRST
if ($LASTEXITCODE) { throw 'Check the S1 fixture' }
$env:RAGGARD_S2_WITHDRAW = $FIRST
$env:RAGGARD_S2_RETRY = $RETRY
try {
    & $PY -B nexus/tests/stdio_client_integration.py --case recovery $NODE $SERVER $FIRST
    if ($LASTEXITCODE) { throw 'Check the S2 fixture and process exits' }
} finally {
    Remove-Item Env:RAGGARD_S2_WITHDRAW, Env:RAGGARD_S2_RETRY
}
~~~

Observed recovery output on both hosts follows.

~~~text
MCP 2.3.0 protocol 2025-06-18 context_query | cancel timeout disconnect withdrawal refusal reconnect denied fresh retry | six exits PASS
~~~

4. Run `node nexus/cli.mjs query orchid --catalog "$FIRST" --repository --json` and repeat with RETRY. Check the exit codes and results above. Confirm every owned child exited and only the retry pair remains. Dispose of all run-owned temporary state, including the second grant. Never recreate FIRST. Start a new run only under fresh permission.

The SDK uses a 20 s startup and discovery limit, 10 s per tool wait and 5 s cleanup. The control process bounded Git to 5 s and the CLI to 10 s. The private outer procedure bounded each Python child to 95 s including SDK imports. No automatic retry. The transport observer depends on MCP Python 2.3.0's internal spawn function and receive stream. Recheck those interfaces on any SDK change. Use private directories without concurrent writers. This local test does not establish cross-tenant filesystem isolation.

## Behavioral proof and review

Run `python -B -m unittest discover -s nexus/tests -p test_stdio_client_integration.py`. The initial recovery controls failed nine assertions (exit 1) against S1 alone. No recovery session started. The first implementation exposed a selector argument collision and the Python 3.10 asyncio timeout type difference. Separating the positional deadline scope from the tool's scope and checking the actual asyncio exception resolved them. The first green set covered 18 tests.

The security reviewer independently confirmed the 21-file preflight and separate retry grant. Mutations demonstrated five false successes for extra data on a withdrawn list, three malformed held replies and an expired reconnect (exit 1). Strict reply and listing checks and a deadline check before cleanup turned all 20 tests green. Engineering review then reproduced a six-second disconnect that passed because cleanup started too late. Both a single slow close and four seconds of close plus two of SDK teardown failed the new controls on the old code (exit 1). One deadline now covers both operations. The regression verifier independently checked 4.9 s accepted and 5.0 and 5.1 s rejected with a controlled clock.

The final focused suite passed 22 tests (exit 0). Coverage.py measured 278 statements and 32 branches for the integration file, 336 statements and 42 branches for the tests, all covered. The native regression verifier independently exercised the actual SDK on each OS. Same-family reviewers used separate temporary directories. Independent process and filesystem checks on each host found zero matching Node children and zero remaining S2 roots. The lead ran both real interfaces separately and integrated the results.

## Regression and remaining limits

- U passed 19 Node controls and 61 Python tests. Use the [verification commands](../../verification.md#commands-and-gates) with isolated COVERAGE_FILE and add `*stdio_client_integration.py` to the include list. All eight measured Python files reached 100% branch and statement coverage. Ruff check, Ruff format check and mypy passed on the example, harness and both unit files.
- A passed with `npm --prefix nexus run parity -- --evidence-agents` on both hosts and `npm --prefix nexus run parity` on Windows. Chromium 148.0.7778.96 with Playwright 1.60.0 covered 1440, 820 and 390 px. The suite checked independent browser access during agent withdrawal, and HTTP and Python refusal. Its separate pin was `0f078b04f53d11cd9b3250b3fb01dac54f7006b2`. Built-in synthetic navigation and mixed-source controls ran only in parity. No leftover parity root was observed.
- `npm --prefix nexus run lint` and `npm --prefix nexus test` passed 315 tests, zero skips and 100% lines, functions and branches. Use offline npm.cmd on Windows. No runtime or UI changes required another product build or screenshot baseline.
- G passed 16 planning tests and the sandbox with 178 requirements, 67 tasks and an exact traceability mapping. OpenSpec 2.4.1 passed strict validation for this change and all 29 items. All 81 local links resolved. Git diff checks passed with line-ending warnings. No dependency graph changes.
- P, T and the full combined R gate remain NOT RUN. The first unverified criterion is 3.1's no-consent stop followed by isolated real Hermes discovery. A usable isolated client on each OS, a fresh grant and separate operator permission for disposable profiles are prerequisites. No ordinary profile, conversation, model, publication, archive or production acceptance was authorized.
