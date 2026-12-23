# Native Windows discovery for Task 3.1

2026-12-21. RG-EVAL-HERMES-STDIO, FR-09 and SCN-07. The lead owned the [P checks](../../../verification.md#commands-and-gates), the guest and the evidence. Independent native reviewers inspected checkpoint integrity, the Windows boundary and the test observations.

## Baseline and isolation

- At Git `6c31cae17cb10382e8db34757a5b66f2cb904322`, the seven [planning inputs](../../../review.sha256) matched `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b`. Before editing, all 42 files in the [previous manifest](../recheck/inputs.sha256) matched. Its SHA-256 was `0eddfee9c612061f49ce30c5fce36e8a7110bc7b0a765dc1196f7a42b4f82adb`. Preserve the [WSL run](../recheck/verification.md#wsl-p-passed-on-the-tested-combination) as historical evidence. The Windows restart changed the eligible Windows runtime. No Linux grant or session was reused.
- After restart the Windows feature was enabled. The operator separately approved the Microsoft Store Sandbox client acquisition only. Before launch there was no registered Sandbox app. After preflight the installed MicrosoftWindows.WindowsSandbox package reported 0.8.114.0. This host change persists. No Hermes installation, model download or additional host configuration was performed.
- The [Windows Sandbox configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file) disabled networking, clipboard, virtual GPU, audio and video input and printer redirection. The guest received a dedicated read-only input directory and a separate empty output directory. No host checkout or host profile mapping. The preflight checked the disposable account, no up non-loopback network interface, no host user home and refused writes to the input mapping. Host profiles were protected by exclusion and never opened for comparison.
- Staged installed MSIX Hermes release 2026.8478.2506.0 Python sources, the bundled interpreter, native libraries, SDK and package metadata, Node, Git, the existing Nexus stdio and CLI code, offline guards and synthetic fixture logic. No installers, ordinary profiles or model files. Verified the archive before running guest-local copies. Archive SHA-256 `c25860586d8f729023251bddc2c270309b03b45b91f1625dae2066f89024f647`. Executed the installed hermes console entry point `hermes_cli.main:main` with native Windows Python. The desktop application was outside scope.
- Used separate guest-local paths for HOME, USERPROFILE, HERMES_HOME, install state, caller working directory, temp and app data. Rebuilt the child environment with only required runtime paths and offline settings. Disabled update checks, lazy installs, shared metrics, telemetry, Git prompts and external Git configuration. No conversations or model inference.

## Results

**P passed on both tested environments.** Windows used the bundled Python CLI in Windows Sandbox. WSL used the installed Python console entry point under Linux with the previously verified native dependencies. These are client discovery results only. No Hermes conversation, inference, production qualification or remote transfer was tested.

| Check | Native Windows, this run | WSL Ubuntu 24.04, retained |
|---|---|---|
| Hermes, mcp, mcp-types, AnyIO | 1.0.8, 2.3.0, 2.3.0, 4.16.0 | 1.0.8, 2.3.0, 2.3.0, 4.16.0 |
| Python, psutil | 3.14.9, 7.2.2 | 3.12.3, 7.2.2 |
| Git, Node | 2.53.0.windows.1, 24.14.0 | 2.56.1, 24.14.0 |
| No consent, no isolation or no grant | Each refused before launch | Each refused before launch |
| Version, help, list, get and configured test | Each exited 0. Exact argv and tools filter matched | Same |
| Missing registration and malformed mapping | Both exited 3, not found | Same |
| Numeric args | Exit 1, diagnostic identified args, list and configuration | Same |
| Live protocol and raw tool | 2025-06-18, one context_query, read-only hint true, scope const repository, no next page | Same |
| Actual Hermes alias | `mcp__raggard__context_query` | `mcp__raggard__context_query` |
| CLI connect time | 1,128 ms | 2,899 ms |
| Fresh positive discovery and shutdown | 1.937 s and 0.050 s | 5.560 s and 0.065 s |
| Empty include list | One raw tool, no registered tools. Discovery 1.868 s, shutdown 0.035 s | One raw tool, no registered tools. Discovery 5.738 s, shutdown 0.071 s |
| Removal | Two successful removals, both fresh lists and registries empty and both fresh probes exited 3. No Node launch after removal | Removal and fresh list, probe and manager verified |
| Cleanup | No surviving guest, test child, profile, registration, grant or host staging directory | Prior guest roots and wheel removed |

The [Windows observations](observations.jsonl) retain only allowlisted fields from the final trial. Each process row gives stage, exit code, stderr byte count and observed events. Registry rows include the discovery result, registered-name inventory and seconds. The separate process watchdog was 35 s including interpreter startup. Connection and discovery times exclude interpreter startup. The server configuration kept connect_timeout 15 and timeout 10. Manager discovery and shutdown were checked against 20 s and 5 s. No tools/call was permitted. The two live registry processes each produced 131 stderr bytes. Only counts were retained. No claim is made about unseen log contents.

For a missing entry, check the effective profile and mcp_servers mapping. For invalid args, restore the two path strings and start a fresh process. The complete names observed on both hosts use double underscores. Treat the single-underscore spelling in the unchanged planning baseline as illustrative.

## Replay with new approval

1. From a fresh checkout of the approved inputs, run `python -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py -v`. All four controls must pass before live work. Recheck the client distribution, package metadata, offline staging consent and guest boundary. Do not use the everyday profile.
2. Use a disposable .wsb configuration with Networking, ClipboardRedirection, VGpu, AudioInput, VideoInput and PrinterRedirection set to Disable. Stage a new read-only runtime folder and a separate empty report folder. Check the guest identity and network interfaces inside the sandbox. Stop if the input mapping is writable, ordinary host paths are visible, or any external interface is active. Use only synthetic status fields in the report. Never execute guest output on the host.
3. Recreate the [indexed fixture](../../../../../../nexus/README.md#check-an-indexed-passage) at the guest-local path. Use [the registration mapping](../verification.md#reproduce-with-current-permission-only) with separate absolute arguments. Measured inputs were `C:\P\Node lab\node.exe`, `C:\P\server lab\nexus\stdio.mjs` and `C:\P\Orchid lab\agent catalog.json`. The grant is bound to the guest path. Check the ordered 21-file preview, four integer zero skip counts and synthetic commit `b072a0976c97f8f3de2cd540290a2022ac79a0f1`. Omit consent, isolation and grant individually with a fail-on-launch sentinel. Issue a fresh agent-only pair after review. Verify the original Git blob and CLI citation for orchid before invoking Hermes.
4. Run the CLI and registry in separate processes from a clean working directory, with Python `-I -B -S -X utf8`, explicit bundled SDK and Win32 support paths, isolated DLL lookup and the installed hermes entry point. Check resolved home and SDK location. Observe real ClientSession.initialize and list_tools returns with sys.monitoring. Reject ClientSession.call_tool at PY_START. Verify Windows process arguments against the exact command and ordered argument list using subprocess.list2cmdline. The observer never fabricates a server result.
5. Exercise missing registration, non-mapping mcp_servers, numeric args and correct configuration. Check `hermes mcp list --json`, `hermes mcp get raggard --json` and `hermes mcp test raggard`. The unchanged [server](../../../../../../nexus/agents/mcp.mjs) requires initialized state before listing. Use the [same registry checks as WSL](../recheck/verification.md#wsl-p-passed-on-the-tested-combination) and require both inventories to match exactly. Test an empty include list as well as the one-tool configuration. No queries through Hermes.
6. Confirm ownership before `hermes mcp remove raggard`. Recheck list, test and the registry in fresh processes after removal. Compare agent catalog and index bytes, end the grant independently, remove private profile and state, close only the test-owned guest and verify `wsb.exe list --raw`. Check the host staging paths are gone.

## Diagnostic and independent checks

The first guest reached malformed arguments but lacked the expected specific evidence. Exit 1 alone was insufficient. The revised client preserved the standard Windows asyncio socketpair for internal loopback wakeups while keeping external guest networking off. A subsequent diagnostic run identified an unrelated denied IPv6 loopback bind by urllib3's _has_ipv6 probe. This attempt remained denied, with only that exact library check excluded from the MCP event list. After a retry with an already existing work directory stopped, each attempt used a fresh working directory. The final run verified the expected diagnostic tokens and all 18 process outcomes. Earlier incomplete trials were discarded and their disposable roots removed.

Independent review required a pre-execution call guard, the Windows command-line argument check and reliable exit logging. The lead applied all three and independently parsed the final output. A fresh native reviewer compared the final harness, configuration and observations, confirming both filters, the diagnostic controls and both fresh-session checks. Input, profile and grant ownership were checked before removal. The host stopped only its tracked guest. The final Sandbox inventory was empty, and the test staging directory was absent. No existing Hermes profile was opened to compare contents.

## Regression and limits

- `python -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py -v` passed 4 tests. The isolated cache exclusion suite passed 6. The [U gate](../../../verification.md#commands-and-gates) passed 19 targeted Node tests and 65 Windows Python tests. Coverage with the ten-module [recheck selection](../recheck/verification.md#recovery) was 100% on 1,264 statements and 230 branches. Ruff, formatting and mypy passed for all six example and test files.
- `npm --offline --prefix nexus run lint` and `npm --offline --prefix nexus test` passed. 315 tests, zero skipped, 100% lines, functions and branches. No application code, SDK, public API, policy or dependency changes. No repeated browser, S1 or S2 trials. The unchanged prior evidence remains linked. T and R remain open.
- The [candidate manifest](inputs.sha256) includes the [decision trail](todo.md) and the original partial manifest as a historical input. Hash raw working files before Git line-ending conversion. No live authority carries forward. The next decision is separate approval of an exact local model, permitted destination for each isolated client and budget.
- Governance passed 16 tests, 178 requirements and 67 task checks. OpenSpec 2.4.1 offline with telemetry disabled passed strict change validation and all 29 items. Git reported only line-ending warnings.
