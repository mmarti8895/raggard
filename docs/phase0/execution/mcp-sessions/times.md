# Local issuer checks on an open MCP session

RG-P0-MCP-TIMES, 21 December 2026, base `b16831a`. This [fixture](../../../../evaluation/dependencies/mcp_qualification/times.py) and report cover one part of [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) after 1.1 for CORE-009, CORE-011, CORE-012 and HUB-024 under [ADR 0015](../../../adr/0015-phase-zero-qualification.md).

The test uses [Issuer.verify](../../../../src/raggard/v1/issuer.py) for every request on one stateful MCP 2.3.0 session. An ephemeral RSA key signs synthetic RS256 access tokens. The local reader map resolves one client and subject to Alice in one tenant. Only a verified `query` operation maps to the fixture's `read:fixture` scope. The verifier retains the synthetic revocation check. The document grants and all three inherited tests stay unchanged. PyJWT and the SDK bearer middleware see the same fixed time.

| Request after initialization | HTTP | Cumulative tool calls |
| --- | --- | --- |
| Read at the exact integer `nbf` boundary | 200 with Alice's marker | 1 |
| Different audience, array audience, string, boolean or fractional `nbf`, future `nbf` or `iat`, expiry at the boundary, admin-only scope | 9 × 401 | 1 |
| Remove the reader, then allow only admin, retrying the original token each time | 2 × 401 | 1 |
| Restore the original reader and retry | 200 with Alice's marker | 2 |
| Revoke the original token and retry | 401 | 2 |

Neither document marker appeared in any denied response. The failing control copied the reader map at setup. After withdrawal the first retry returned `200 != 401`. Passing the current map to the issuer fixed the stale grant. This checks operation withdrawal before tool dispatch. The [earlier document withdrawal test](../mcp-48/REPORT.md) still checks filtering inside the tool.

Keep 3.4 open. This local mapping demonstrates one synthetic permission and tenant. It does not establish production trust, remote ingress, key management, streaming revocation, durable audit or the remaining adapter contracts.

## Reproduction

Use PowerShell 7 at the checkout root with the [session prerequisites](REPORT.md) and [MCP-48 isolation](../mcp-48/REPRODUCE.md). The command verifies both historical guides and adds two LF-normalized source files to the private filesystem. It retains the interpreter pin, [28 wheel hashes](../mcp-closure-46/wheels.json), namespace checks, resource limits, audit hook and deadlines. Only the three evaluation files contribute to fixture coverage.

~~~powershell
$ErrorActionPreference='Stop'
$report=(Get-Content -Raw docs/phase0/execution/mcp-sessions/REPORT.md).Replace("`r`n","`n")
$sha=[Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($report))
if ([Convert]::ToHexString($sha) -ne '1e9d9427f882570a1cda8efc3288dce762dda4c11b73e1de34b99bdc9ca2d3e0'){throw 'Session guide drift'}
$script=$report.Split('```')[1].Substring('powershell'.Length)
$inputs=@'
for file,expected in [
    ('src/raggard/v1/issuer.py','27e10eefd9e8f077881fb38d6fe6b50c1837260d51f45997dee750611b3e84d3'),
    ('evaluation/dependencies/mcp_qualification/times.py','05e95b8099129b94d0827df048618ab1496c31a2efb9878b1ca3ac3f1b2dffcd'),
]:
    data=Path(file).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==expected
    Path('/tmp',Path(file).name).write_bytes(data)
    print(file,expected,flush=True)
'@
$script=$script.Replace("sessions=Path(", $inputs+"`n"+"sessions=Path(")
$script=$script.Replace("'/tmp/sessions.py']","'/tmp/sessions.py','/tmp/times.py']")
$script=$script.Replace('import sessions','import times').Replace('loadTestsFromModule(sessions)','loadTestsFromModule(times)').Replace('result.testsRun==3','result.testsRun==4')
$script=$script.Replace('probe.py","sessions.py','probe.py","sessions.py","times.py')
$script=$script.Replace('$check | python3.12.exe',@'
$check=$check.Replace('MYPYPATH=td','MYPYPATH=td+os.pathsep+str(Path("src/raggard/v1").resolve())')
$check | python3.12.exe
'@)
& ([scriptblock]::Create($script))
~~~

All seven closure tests and four isolated tests passed. Coverage 7.18.0 measured all 64 statements and four branches in `times.py`, all 192 statements and 20 branches across the fixtures. Ruff 0.17.7 passed lint and format checks. Mypy initially inferred `object` for the mixed claim dictionaries. After typing the table and correcting a stray colon, mypy 1.18.2 passed on all three fixtures under Windows Python 3.13.14 with the historical import policy. The launcher used Windows Python 3.12.10. The isolated child used the pinned Ubuntu Python 3.12 interpreter. With telemetry disabled, `openspec validate rg-p0-deps --strict` passed.
