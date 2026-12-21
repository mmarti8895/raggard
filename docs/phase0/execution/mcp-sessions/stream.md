# Withdrawing access during a single MCP tool call

RG-P0-MCP-STREAM, 21 December 2026, base `8020d3a`. The [isolated fixture](../../../../evaluation/dependencies/mcp_qualification/stream.py) and this report contribute to [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) after 1.1 for CORE-009, CORE-011, CORE-012 and HUB-024 under [ADR 0015](../../../adr/0015-phase-zero-qualification.md).

The [issuer test](times.md) checks separate requests on an open session. This test checks [reauthorization before release](../../../contracts/domain.md) within one request. MCP 2.3.0 initialized a stateful session with an ephemeral RS256 token. The SDK checked the resource and scope. The tool read a synthetic marker and reported progress. After the ASGI transport accepted that event, the fixture applied one change and signaled the waiting tool. No sleep or network was involved. Each new case restored the original local permissions.

The failing control returned the previously read marker. All four initial changes leaked it in both text and structured output (`'alpha-only' unexpectedly found`). Rechecking [Issuer.verify](../../../../src/raggard/v1/issuer.py), the revocation set, the admitted identity including tenant, and the current document grant before returning fixed those failures in the fixture.

Independent review by the integration lead found a second stale reference. Removing the entire principal entry left the old document dictionary readable. The new removal case reproduced the disclosure. Looking up the principal in the live grant map again at release closed it. Advancing the frozen clock to the exact token expiry after progress also yielded a denial.

| In-memory audit sequence | Final tool output |
| --- | --- |
| admit → progress → unchanged → release | Authorized marker |
| admit → progress → withdraw-reader → deny | unavailable |
| admit → progress → rebind-tenant → deny | unavailable |
| admit → progress → revoke-token → deny | unavailable |
| admit → progress → withdraw-document → deny | unavailable |
| admit → progress → remove-grant → deny | unavailable |
| admit → progress → expire-token → deny | unavailable |

Each response was HTTP 200 with two server-sent events, one progress notification and one matching result. Both result representations agreed. The six denied bodies contained neither document marker. The test checks the exact audit sequences above and excludes the bearer token and session identifier from the event bodies.

Keep 3.4 open. This single-reader test checks the tool's decision before it hands its result to the SDK. It does not cover revocation while the SDK buffers or transmits that result, remote ingress, reconnect or replay, durable audit admission, production identity or other adapters. Streaming remains disabled in the product.

## Reproduction

Use PowerShell 7 at the checkout root with the [issuer prerequisites](times.md#reproduction) and [MCP-48 isolation](../mcp-48/REPRODUCE.md). The command checks the LF-normalized guide and adds only the new source to the private filesystem, coverage and type checks. The inherited script verifies the other guides, issuer, fixtures, interpreter and [28 wheel hashes](../mcp-closure-46/wheels.json). It retains the namespace checks, audit hook, resource limits and deadlines.

```powershell
$ErrorActionPreference='Stop'
$guide=(Get-Content -Raw docs/phase0/execution/mcp-sessions/times.md).Replace("`r`n","`n")
$sha=[Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($guide))
if ([Convert]::ToHexString($sha) -ne '35fe9976d5ad22abb11c175f0528b2373408d3bd3f1c921b545205fe32c05aaf'){throw 'Issuer guide drift'}
$script=$guide.Split('~~~')[1].Substring('powershell'.Length)
$script=$script.Replace('for file,expected in [',@'
for file,expected in [
    ('evaluation/dependencies/mcp_qualification/stream.py','116b32d3e368cb8e3d0b4dc2658fabfde29c7e58c85e1a9f5c788cfbf0aae4d7'),
'@)
$script=$script.Replace("'/tmp/times.py']","'/tmp/times.py','/tmp/stream.py']")
$script=$script.Replace('import times','import stream').Replace('loadTestsFromModule(times)','loadTestsFromModule(stream)').Replace('result.testsRun==4','result.testsRun==5')
$script=$script.Replace('sessions.py","times.py','sessions.py","times.py","stream.py')
& ([scriptblock]::Create($script))
```

All seven closure tests and all five isolated tests passed. Coverage 7.18.0 measured 101 statements and 10 branches in `stream.py` and 293 statements and 30 branches across all four fixtures, with zero misses. Ruff 0.17.7 passed lint and formatting. Mypy 1.18.2 initially flagged indexing optional claims. After the test asserted the entire expected claims map, all four files passed with the inherited import policy. Windows Python 3.12.10 launched the checks, Windows Python 3.13.14 ran mypy and the pinned Ubuntu Python 3.12 ran the fixture. With telemetry off, `openspec validate rg-p0-deps --strict` passed.
