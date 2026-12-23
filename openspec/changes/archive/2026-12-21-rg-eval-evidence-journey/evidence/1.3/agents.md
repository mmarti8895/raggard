# 1.3 Verify real query clients

A with an empty capture map failed with `http: missing` (exit 1) after the existing transport comparisons. Connected each actual process to the raw blob comparison. U passed 11 controls and 45 adapter tests, with 100% helper coverage. Strict validation passed.

Both agent runs exited 0 with 25, 4 and 14 HTTP, Python and MCP cases. The launchers returned help and one JSON hit on closed stdin from a temporary caller directory with spaces. All reported the same result as HTTP. The real MCP initialize, initialized, tools/list and tools/call exchange used 2025-06-18. Separate PowerShell 5.1 and 7 launcher regressions passed.

| Host | Command | Launchers checked |
|---|---|---|
| Windows, Node 24.14.0, Git 2.53.0.windows.1, Python 3.10.11 | `npm.cmd --prefix nexus run parity -- --evidence-agents` | raggard.cmd, raggard.ps1 |
| Ubuntu 24.04 WSL, Node 24.14.0, Git 2.56.1, Python 3.12.3 | `PYTHON=python3 npm --offline --prefix nexus run parity -- --evidence-agents` | raggard |

## Selection manifests

Both hosts reproduced pin `0f078b04f53d11cd9b3250b3fb01dac54f7006b2`. Each manifest below describes a separate preview and save from the same synthetic checkout. The selection contains every decimal suffix from 00 through 20 inclusive with two digits. The client checks the literal list and the echoed publication plan.

| Audience | Pair | Approved paths | Count | Skipped |
|---|---|---|---:|---:|
| Agent | agent catalog.json and its .keywords | docs/guide-00.md through docs/guide-20.md | 21 | 0 |
| Browser | browser catalog.json and its .keywords | docs/guide-00.md through docs/guide-20.md | 21 | 0 |

The only approved match was `docs/guide-20.md`, line 2, [11,25), `Orchid blooms.`. The one claim pointed to the matching evidence. The entire blob matched [the independent digest](../1.2/comparison.md). No browser observation counts in this subset.

Independent engineering review found that the test only requested the protocol version. Added assertions for the negotiated version and the exact one-tool list (`context_query`). A passed again on both hosts, including those assertions.
