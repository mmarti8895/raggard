# Run the paired approval and read comparison

From the repository root use PowerShell 7 and the reviewed [MCP-48](../execution/mcp-48/REPRODUCE.md)
profile. This recipe reuses its launcher, [Workflow-54 wheel selection](../execution/workflow-54/wheels.json),
source checks, WSL user, private mount, network and PID namespaces, temporary filesystem, timeouts,
resource limits, capability checks and offline coverage tool. No installation, connection, worker,
cache, provider or application server is needed. Only synthetic records enter the two engines.

Review both files before running. The first block checks the recipe digest, prepares the two source paths
and runs the offline type and style checks. The second uses that same PowerShell session to run the paired
experiment. Success requires both tests, 100% branch and line coverage for each file, identical independent
event records and a zero exit code. Plain host test discovery exercises only the narrow engine.
The lab sets its own paired-test flag on the isolated child. The launcher rejects skipped tests.

~~~powershell
$ErrorActionPreference='Stop'
$recipe=[IO.File]::ReadAllText((Resolve-Path 'docs/phase0/execution/mcp-48/REPRODUCE.md')).Replace("`r`n","`n")
if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($recipe))) -ne '72197f6eab486260adb66b1ee523d430548c3d8aa90653cac8f0ad23de0947fb'){throw 'Unexpected launcher'}
$recipe=$recipe.Replace('evaluation.dependencies.test_mcp_closure','evaluation.dependencies.test_migration_routes').Replace('mcp-closure-46/wheels','workflow-54/wheels')
$recipe=$recipe.Replace('699f0cf7b494b443eb1d0851a06a5e59cb9b205be08bef9770ee67f4915e2ad9','ba9e9934da3eb3c11e113e4d108e17db1b3fe40ff15b5a307dc8d157db049e7f')
$test='tests/evaluation/test_runtime_comparison.py'
$module='evaluation/runtime/comparison.py'
$recipe=$recipe.Replace('evaluation/dependencies/mcp_qualification/probe.py',$test)
$recipe=$recipe.Replace('6643f828cd571aa4a9ec04a7fd4b63099329fe678a1bf2e443b1053325319165','d5289f6bd9b832099ef7c1413e3d509f0518254193335cf9dde2502e6c06fbab')
$checks=$recipe.Split('~~~powershell')[2].Split('~~~')[0].Replace('rg48-mypy','rgruntime-mypy')
$checks=$checks.Replace('"'+$test+'"],env','"'+$test+'","'+$module+'"],env')
uvx --offline ruff check $module $test
if($LASTEXITCODE){throw 'Lint failed'}
uvx --offline ruff format --check $module $test
if($LASTEXITCODE){throw 'Formatting failed'}
& ([scriptblock]::Create($checks))
if($LASTEXITCODE){throw 'Source checks failed'}
~~~

~~~powershell
$stage=@'
target=Path('/tmp/evaluation/runtime/comparison.py')
module=Path('evaluation/runtime/comparison.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(module).hexdigest()=='f0b060d9244e54c24dee5afc72c357af52673a87affeeaf1e72556b7e426afc8'
target.parent.mkdir(parents=True)
target.write_bytes(module)
print('engine',hashlib.sha256(module).hexdigest(),flush=True)
'@
$run=$recipe.Split('~~~powershell')[1].Split('~~~')[0]
$run=$run.Replace('source=Path(', $stage+"`nsource=Path(")
$run=$run.Replace("include=['/tmp/probe.py']", "include=['/tmp/probe.py','/tmp/evaluation/runtime/comparison.py']")
$run=$run.Replace("'LANG=C.UTF-8'", "'LANG=C.UTF-8','RAGGARD_PAIRED_LAB=1'")
$run=$run.Replace('MCP experiment','Runtime comparison')
& ([scriptblock]::Create($run))
if($LASTEXITCODE){throw 'Comparison failed'}
~~~
