# MCP session ownership and closure

On 20 December 2026 the pinned MCP 2.3.0 server rejected all six denied requests before tool execution. Two synthetic subjects shared an issuer and client. Each had a valid signed token, one live session and one readable document.

| Sequence | HTTP result | Cumulative tool dispatches |
| --- | --- | --- |
| Bob tried to read Alice's document on her session and close it. Alice tried the reverse. | Four 404 responses | 0 |
| Alice read her document, closed her session and repeated the read. | 200, 200, 404 | 1 as Alice |
| Bob read his document, closed his session and repeated the read. | 200, 200, 404 | 2 in order, Alice then Bob |

Each authorized read returned its owner's marker. Neither marker appeared in any denied response body. Bob's read succeeded after Alice closed her session. As a failing control, using the session owner's token in the first denial check produced `AssertionError: <HTTPStatus.OK: 200> != 404`. The [final test](../../../../evaluation/dependencies/mcp_qualification/sessions.py) uses the other subject's token. The SDK and [MCP-48 fixture](../mcp-48/REPORT.md) stayed unchanged.

RG-P0-MCP-SESSIONS owns this report and the new test at base `d503976`. It contributes to [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) after 1.1 for CORE-009, CORE-011, CORE-012 and HUB-024. Keep 3.4 open. This in-process result covers two subjects on the same client. Remote transport, production identity, revocation during streaming, durable audit and the remaining dependencies still need separate evidence.

## Reproduction

Use PowerShell 7 at an LF checkout root with the [MCP-48 prerequisites](../mcp-48/REPRODUCE.md). The commands check the original guide digest before extending its isolated run with the new source. They preserve the interpreter pin, [28 wheel hashes](../mcp-closure-46/wheels.json), namespace and resource checks, audit hook and deadline. The subclass runs the two inherited regressions and the new case.

The default Windows Python 3.10 could not resolve cached coverage 7.18.0 offline. The cached mypy launchers referenced a missing Python 3.13.2. The commands use the existing tool modules directly. On another prepared host, set `$tools` and `$ruff` to the matching cached locations. The WSL child still used Ubuntu 24.04 Python 3.12.3.

```powershell
$ErrorActionPreference='Stop'
$guide=(Get-Content -Raw docs/phase0/execution/mcp-48/REPRODUCE.md).Replace("`r`n","`n")
$sha=[Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($guide))
if ([Convert]::ToHexString($sha) -ne '72197f6eab486260adb66b1ee523d430548c3d8aa90653cac8f0ad23de0947fb'){throw 'Guide drift'}
$blocks=$guide.Split('~~~')
$tools="$env:LOCALAPPDATA\uv\cache\archive-v0\QoKhoFr1HyzSJxVpkgxq-\Lib\site-packages"
$run=$blocks[1].Substring('powershell'.Length)
$run=$run.Replace('python -B -m unittest','python3.12.exe -X utf8 -B -m unittest')
$run=$run -replace '(?m)^\$cov=.*$', '$cov=Join-Path $tools coverage\__init__.py'
$extra=@'
sessions=Path('evaluation/dependencies/mcp_qualification/sessions.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(sessions).hexdigest()=='7692be4a52986d54cd61e55a05d5baea3cdb6e7526a4dda21599eedd6c44516f'
Path('/tmp/sessions.py').write_bytes(sessions)
print('sessions',hashlib.sha256(sessions).hexdigest(),flush=True)
'@
$run=$run.Replace('child=r"""',$extra+"`n"+'child=r"""')
$run=$run.Replace("include=['/tmp/probe.py']","include=['/tmp/probe.py','/tmp/sessions.py']")
$run=$run.Replace('import probe','import sessions').Replace('loadTestsFromModule(probe)','loadTestsFromModule(sessions)').Replace('result.testsRun==2','result.testsRun==3')
& ([scriptblock]::Create($run))

$ruff="$env:LOCALAPPDATA\uv\cache\archive-v0\nys_J912wNC2YX6EoIfDr\Scripts\ruff.exe"
$folder='evaluation/dependencies/mcp_qualification'
& $ruff check $folder
if ($LASTEXITCODE){throw 'Lint failed'}
& $ruff format --check $folder
if ($LASTEXITCODE){throw 'Format failed'}
$check=$blocks[3].Substring($blocks[3].IndexOf('import hashlib')).Split("'@ | python")[0]
$env:MCP_TOOLS=$tools
$check=$check.Replace('"uvx","--offline","--python","3.13","mypy==1.18.2"', @'
"python3.13.exe","-I","-B","-S","-c","import os,sys,runpy;sys.path.append(os.environ['MCP_TOOLS']);import mypy.version;assert mypy.version.__version__=='1.18.2';runpy.run_module('mypy',run_name='__main__')"
'@)
$check=$check.Replace('os.path.join(os.environ["TEMP"],"rg48-mypy")','os.path.join(td,"cache")')
$check=$check.Replace('evaluation/dependencies/mcp_qualification/probe.py','probe.py","sessions.py')
$check=$check.Replace('env=dict(os.environ','cwd="evaluation/dependencies/mcp_qualification",env=dict(os.environ')
$check | python3.12.exe -I -B -S -
if ($LASTEXITCODE){throw 'Type check failed'}
```

All seven closure tests and all three isolated tests passed. Coverage 7.18.0 measured 31 statements and four branches in `sessions.py`, 128 statements and 16 branches with `probe.py`, zero misses. Ruff 0.17.7 passed lint and formatting. Mypy 1.18.2 checked both files using Windows Python 3.13.14 and the original dependency stub policy.

The default Windows planning run hit a decoding error. With UTF-8, the CRLF checkout failed the four PRD digest checks. In the detached LF checkout `python3.12.exe -X utf8 -I -B scripts/verify_planning.py` passed for 178 requirements and 65 tasks. `OPENSPEC_TELEMETRY=0 openspec validate rg-p0-deps --strict` passed with the cached CLI.
