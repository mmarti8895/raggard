# Task 2.2 · Independent SDK evidence

2026-12-21 · RG-EVAL-HERMES-STDIO · FR-08, FR-09 and SCN-07 · PASS for A and S1 on the tested hosts. The first open criterion is SDK interruption and recovery in 2.3. All temporary grants ended.

## Candidate and boundary

The clean starting commit was `9425d422ee45b8508e0dfc964adf2f70f5dbba2a`. The seven [reviewed inputs](../../review.sha256) reproduced the approved SHA-256 `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b` after restoring task markers in memory. All 14 [offline inputs](../inputs.sha256) and four distinct earlier inputs matched before work. The [candidate manifest](inputs.sha256) covers the integrated files on top of that base. It supersedes only the prior status and backlog hashes. The dependency graph, RTM, runtime and approved specifications stay unchanged. Only the task marker changed within planning.

The lead owned both [integration](../../../../../nexus/tests/stdio_client_integration.py) and [unit](../../../../../nexus/tests/test_stdio_client_integration.py) files, evidence and task records. The two plan reviews checked the standalone pin versus the parity history, then the independent permission and test boundaries. Keep the public example unchanged, reuse its response validator, and run the original parity oracle. Only integration tests need to drive intentionally invalid inputs. The user separately allowed the unmodified parity suite's built-in synthetic navigation and mixed-source cases. They did not expand either evaluation grant.

## Compatibility and observed outcomes

| Gate | Windows x64 | Ubuntu 24.04 on WSL |
|---|---|---|
| Native Python / Git / Node | 3.13.14 / 2.53.0.windows.1 / 24.14.0 | 3.12.3 / 2.56.1 / 24.14.0 |
| MCP / mcp-types / AnyIO / Pydantic | 2.3.0 / 2.3.0 / 4.16.0 / 2.14.4 | Same |
| A agents, exit 0 | 46 cases, cmd and PowerShell, HTTP, Python and MCP | 46 cases, POSIX launcher, HTTP, Python and MCP |
| A browser, exit 0 | 49 total cases, Chromium 148.0.7778.96, Playwright 1.60.0, shell 1223 | Browser run on Windows only |
| S1 example from outside checkout | Three SDK sessions, exit 0 each, one JSON line and empty stderr | Same |
| S1 integration from root | Exit 0, MCP 2025-06-18, one read-only context_query, six calls | Same |
| Cleanup | Pair unchanged before disposal, zero matching Node children or fixture roots afterward | Same |

The client was the actual Python SDK shipped with the installed Windows package 2026.8478.2506.0. No Hermes process ran. Direct WindowsApps interpreter and native library execution was denied. The project interpreter alone lacked MCP. The successful Windows client used installed CPython 3.13, compatible existing uv environment packages for Pydantic and rpds, installed CPython 3.13 pywin32 native modules from AMDChat, and the SDK bundle for its Python support modules. The bundled SDK site preceded the directory with unrelated 1.25.0 metadata. No AMD application or model ran. WSL used native CPython and the existing Linux rg-v1 environment for native dependencies, then read platform-independent SDK modules from the mounted bundle. This establishes two native stdio transports with the same SDK distribution. It does not qualify a standalone Linux installation or an ordinary Hermes profile.

### FR-08 and SCN-07 · Evidence and citation

S1 checked `b072a0976c97f8f3de2cd540290a2022ac79a0f1`, `docs/guide-00.md` through `docs/guide-20.md` in order, zero skips. Each run received only its own private agent catalog and index. The CLI, external example and integration agreed on lexical `nexus-eval/1`, complete, one claim to e1, the preview's source ID and the verbatim-match warning. The raw Git blob was 25 bytes with SHA-256 `612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2`. Line 2 of `docs/guide-20.md` at UTF-8 bytes [11,25) was `Orchid blooms.`. The integration compared text JSON to structured content and rechecked the hit after both refusals. The example and CLI also agreed on both misses.

A ran the existing [checkJourney](../../../../../nexus/tests/evidence-journey.mjs) comparisons at **its own pin** `0f078b04f53d11cd9b3250b3fb01dac54f7006b2`. Each approval previewed the same 21 docs and used a fresh pair. Chromium checked the independently paired citation, keyboard controls, clearing stale results, withdrawal, cancellation, timeout, offline mode and recovery across 1440, 820 and 390 px widths. Raw MCP frame parsing, launcher outcomes, agent withdrawal and fresh pair checks passed. A's recovery checks do not establish S2.

### FR-09 · Capability, refusal and isolation

Both S1 clients used absolute spaced Node, server and catalog paths, with two distinct server arguments. The SDK initialized, sent initialized and discovered one unpaginated closed-world, read-only tool. Repository scope, query type, lexical retrieval, exclusive selectors and the exact 21 source IDs matched. No external service, semantic model, bearer, browser pairing or profile was needed. `NoSuchIdentifierQWZT99` and excluded-only `zinnia` returned successful `insufficient_evidence`, empty answer, claims and evidence, and the same no-match warning. The real SDK sent the hidden ID and the mixed selector to the server. Both returned error results, respectively generic unavailable and scope guidance. Neither returned structured content, extra metadata or stale text.

The outer launcher inherited only the needed OS paths and system variables. Home, application data and temporary storage were disposable. Git global and system configuration, interactive prompts and lazy fetch were disabled. No provider settings were passed. The SDK's empty explicit environment still inherits a platform allowlist, so isolate the parent too. The first Windows run left four OS cache files under a literal `%SystemDrive%` directory. Isolated metadata-only trials reproduced four files in the caller with the variable absent and zero there with SystemDrive and ProgramData directed to temporary storage. The lead removed only the confirmed test files and empty directories and repeated Windows S1 with a fresh pair. No cache remained in the checkout. OS process checks scoped to the unique temporary stdio path and temporary directory checks found zero leftovers on both hosts. The parity runs likewise left zero parity roots. No live grant, catalog, raw session, credential or private path was saved.

## Reproduce under fresh permission

1. Verify the [candidate hashes](inputs.sha256), approval scope, SDK provenance and [gate instructions](../../verification.md#commands-and-gates). Use existing trusted interpreters only. The observed SDK launch used `-I -B -S -X utf8`, explicit site directories on `sys.path`, and `runpy.run_path(sys.argv[0], run_name="__main__")` after setting the script arguments. This skips profile startup and .pth files. On Windows register the existing pywin32_system32 directory with `os.add_dll_directory` for the process lifetime. Check the loaded module location against the SDK site and inspect `importlib.metadata.version` for mcp and mcp-types before any request. Stop on ambiguity. The commands below assume a Python executable with that approved SDK environment.
2. Use the [standalone preparation](../../../../../nexus/README.md#check-an-indexed-passage) in a private temporary parent. Preview the Git commit and paths above before saving `Orchid lab/agent catalog.json` beside `Orchid lab/checkout`. Use the default principal and the fresh matching .keywords file. No browser grant in S1. Point NODE at a trusted absolute executable (a spaced symlink on Linux), SERVER at a byte-identical spaced copy of nexus/stdio.mjs with its modules and CATALOG at the agent file. Set ROOT to the absolute checkout. Use separate quoted arguments.
3. From a private caller outside the checkout run the example for each keyword, checking CLI and the original. From ROOT run the integration. Use `& $PY` and `& $NODE` in PowerShell. Run the equivalents below in the isolated environment.

~~~sh
"$NODE" "$ROOT/nexus/cli.mjs" query orchid --catalog "$CATALOG" --repository --json
for word in orchid NoSuchIdentifierQWZT99 zinnia
do
  "$PY" "$ROOT/nexus/examples/stdio_query.py" "$NODE" "$SERVER" "$CATALOG" "$word" || exit 1
done
cd "$ROOT" || exit 1
"$PY" nexus/tests/stdio_client_integration.py --case query "$NODE" "$SERVER" "$CATALOG"
~~~

Expected one integration line, observed on both systems.

~~~text
MCP 2.3.0 protocol 2025-06-18 context_query | hit, two misses, two refusals, repeat hit PASS
~~~

The bounds were 20 s for SDK startup and discovery, 10 s per tool wait, 5 s for cleanup, 5 s for the Git control and 10 s for the CLI control. The outer per-process safeguard was 95 s including interpreter imports. No automatic retries. Close the client, verify child exit and unchanged pair, then dispose only of owned temporary state. A rerun needs a new selection and grant.

## Behavioral tests, review and regression

Run `python -B -m unittest discover -s nexus/tests -p test_stdio_client_integration.py`. The missing-file error and a metadata mock import issue were setup failures. Against the initial single-query implementation, seven tests exposed 11 behavioral failures (exit 1), including a shifted line despite CLI agreement, unchecked discovery, skipped calls and unfiltered stale replies. The exact request sequence, independent original and strict reply checks turned these green. An additional cancelled-scope control failed on false success (exit 1). Refusing a cancelled scope before success and isolating the cleanup deadline calculation closed that gap. This deterministic guard does not simulate live interruption.

The native regression verifier reproduced acceptance of an unusable schema and extra denial metadata. The security reviewer independently reproduced hidden metadata on a miss and refusal. New controls exposed seven failures (exit 1) across schema, extra fields, inherited environment and non-private pairs. The harness now verifies the required string query and array selector, checks result and block metadata, filters Git and CLI settings, rejects linked or oversized inputs and exercises an existing browser pair in the negative test. Both reviewers rechecked the exact harness and test hashes independently. All 14 tests passed (exit 0), including the reviewers' additional mutations. Their scope was offline. The lead ran the live interfaces. Same-family native reviewers supplied independent passes, with no external reviewer service.

All final commands below exited 0. Use offline npm and the existing browser cache. Use npm.cmd on Windows and PYTHON=python3 on WSL.

- A ran `npm --prefix nexus run parity -- --evidence-agents` on both hosts and `npm --prefix nexus run parity` on Windows. No semantic flag.
- U passed 19 Node tests. From nexus, the [branch coverage commands](../../verification.md#commands-and-gates) with the additional include pattern `*stdio_client_integration.py` passed 53 Python tests. Coverage.py 7.16.2 measured all 128 statements and 10 branches of the harness, plus 188 statements and 8 branches of its tests. Both 100%. Ruff check and format check and mypy passed on the four client files including the two unit suites.
- `npm --prefix nexus run lint` and `npm --prefix nexus test` passed 315 tests, zero skipped, 100% lines, branches and functions. The CLI search and DOM subset passed 32 tests, both PowerShell launcher scripts passed including the expected missing-Node control. The browser script ran from an isolated screenshot directory against the unchanged code. All three widths passed with 29 renders. The five stdio captures matched the [reviewed images](../1.3/) byte for byte. No screen-reader claim.
- G passed 16 planning tests. The sandbox verified 178 requirements and 67 tasks with complete mapping and no dependency cycle. OpenSpec 2.4.1 passed strict change validation and strict tree validation (29 passed, zero failed). All 70 local links resolved. Git diff checks passed with Windows line-ending warnings. Compare raw working-tree bytes before any Git conversion. The evaluation task remains blocked after 2.2. S2, P, T and the combined final R gate were NOT RUN. Production readiness, publication and archive remain outside scope.

## Next checkpoint

Task 2.3 owner takes the integration file only after new local recovery authorization. Recheck candidate inputs and both SDK paths. Request fresh synthetic grants for the initial selection and independently reviewed retry on each host, with explicit withdrawal of the disposable agent pair. First demonstrate interruption of an in-flight request and rejection of any late reply. No existing approval carries forward. Hermes profile use and a model conversation each require separate later decisions.
