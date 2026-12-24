# F-WINDOWS • supplemental results, still open

20261224-759c11f0-walkthrough, Windows, section-index/v1. SECTION-INDEX/3.1–3.2, archived 3.1, FR-08 and CW-06. Original scope “CLI, REST, Python, MCP and independently paired Chromium; 61 parity cases”. [Inputs](../inputs.md) and [earlier failure](../../20261223-759c11f0/checks/F-WINDOWS.md).

The original default npm.cmd --offline --prefix nexus run parity stopped after 25 plus four comparisons. The new offline preflight reproduced spawnSync EPERM for both pwsh.exe and the installed absolute PowerShell 7 executable with -NoProfile -NonInteractive -Version. No new full invocation or waiver. The sandbox also denied the native catalog's private ACL operation. The observed exit 4 left the output directory empty. The separate approved checks below answer narrower questions.

## Operators and fixture

The lead and fresh independent operator used the [native commands](../../../verification.md) on separately built fixtures. Each used tests/repository.mjs and the exact verifySections rows in tests/parity.mjs. Verified pin bf81d1ba77236c48f41e500ecc6019669952d182 and SHA-256 1164d201cbea121a09cf1161d9d372d86084f6ce6f91145b8dc778ea11df059d for the 14,005-byte docs/guide-20.md. Both Windows launchers used the following argv with a 20-second ceiling, closed stdin, paths with spaces and fresh destinations. Verify output equals preview and both catalog and companion exist. Withdrawing the catalog by private rename must deny the next query.

~~~text
<launcher> catalog --repo <checkout> --include docs --indexed --json
<launcher> catalog --repo <checkout> --include docs --indexed --commit <pin> --output <fresh-file> --json
<launcher> query <term> --catalog <fresh-file> --repository --json
~~~

CMD and PowerShell passed two cycles each for the lead and one each for the independent operator. Preview created nothing. Explicit publication and queries exited 0. Withdrawing the grant yielded exit 3 with empty stdout. Each fresh approval restored all three hits. NoSuchIdentifierQWZT99 and zinnia returned insufficient_evidence and empty claims and evidence.

| Search | Line | Exact UTF-8 bytes | Slice |
| --- | ---: | --- | --- |
| Leftsignal | 331 | [4620,4631) | Leftsignal. |
| Rightsignal | 333 | [4644,4656) | Rightsignal. |
| Finalmarker | 1001 | [13993,14005) | Finalmarker. |

## Paired browser

Issued dedicated browser grants through the existing onboard API, checking preview against the pin and 21 selected paths before explicit publication. No CLI or agent grant reused. Ran the unmodified child from the detached nexus directory under an isolated loopback-only identity. Equivalent Node fork call for each of withdraw and restart, with a different approved file each time, from an inline Node probe.

~~~js
fork("tests/parity.mjs", ["--browser-session", file, scenario, "Finalmarker"],
     { cwd: nexus, env: cleanEnv, execArgv: [], timeout: 90000, windowsHide: true })
~~~

Lead and independent operator each received three identical IPC observations per scenario, exit 0. Compared hits and misses above against raw Git bytes. The child checks focus outlines, pairing, keyboard citation and return, live status, axe and overflow. At 390, withdrawal denied the open citation with 403 and cleared results. At 1440 the interruption case checked cancellation, timeout and disconnection. Recovery and raw citations passed at all three widths. Server closure and empty error checks passed. The independent probe initially failed to resolve a module before creating a fixture. It used the absolute candidate module on retry.

[Phone citation](../390-citation.png) • [withdrawn](../390-withdrawn.png) • [tablet citation](../820-citation.png) • [desktop recovery](../1440-recovery.png) • [timeout](../1440-timeout.png)

Inventoried screenshots before the next scenario could overwrite them. [Withdrawal](../withdraw.images), [cumulative restart](../restart.images) and [independent cumulative restart](../independent-restart.images). The latter contains earlier files as well as newly generated ones. See [G](G.md) for the single visual difference.

## Agent checks

The lead ran a bounded inline Node harness against the existing entry points below. It used two fresh agent-only grants from the same pinned synthetic input. The server received a process-local synthetic token. Only MCP received stdio requests. Browser and native grants were separate.

~~~text
node http.mjs <grant> 0
POST /eval/v1/query  { "query": "<term>", "scope": "repository" }
python.exe -B -c <nexus_eval.query loop from tests/parity.mjs pythonQueries> <loopback-port>
node stdio.mjs <grant>
~~~

Each cycle compared HTTP, Python and initialized read-only MCP context_query for the five terms plus hidden source ID. Required six-second response timeouts, a 16-second Python batch ceiling and 60-second child lifetime. Authentication absent 401, browser origin 403, management route 404, hidden source 404 or MCP tool error. Correct protocol version and only context_query advertised. Ten JSON-RPC replies per cycle, no extra stdout. Withdrawal yielded HTTP and Python 404, an empty tool list and a tool error from the same MCP process. Closed endpoint refused connections, Python disconnected status 0. A fresh grant reproduced the hits.

The SHA-256 of JSON.stringify of the five successful response bodies in table order followed by the two misses was 5ac10669d4750c8cbb361e10e3792e8debb761e1c1d25064af6cf10dd2fcb636 on both HTTP cycles, with deep equality to Python and MCP. Additional fresh CMD and PowerShell grants each matched the same digest and refused after withdrawal. These observations cannot establish default suite coverage. [Cleanup and owners](../review.md).
