# Run the in-process workflow candidate

PowerShell 7 from the repository root. Use the [MCP-48 environment](../mcp-48/REPRODUCE.md), the same reviewed Ubuntu profile, all 42 [archived inputs](wheels.json) and the cached development tools. No application endpoint is installed or started. The launcher below checks the complete prior recipe before reusing its first code block. It changes the offline prerequisite, wheel inventory, probe and expected test count. Keep the private namespace, remapped identity, process, network and time limits intact.

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$source=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/mcp-48/REPRODUCE.md")).Replace("`r`n","`n")
if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($source))) -ne '72197f6eab486260adb66b1ee523d430548c3d8aa90653cac8f0ad23de0947fb'){throw 'Unexpected launcher'}
$script=$source.Split('~~~powershell')[1].Split('~~~')[0]
$script=$script.Replace('evaluation.dependencies.test_mcp_closure','evaluation.dependencies.test_migration_routes').Replace('mcp-closure-46/wheels','workflow-54/wheels').Replace('mcp_qualification/probe','workflow_qualification/probe')
$script=$script.Replace('699f0cf7b494b443eb1d0851a06a5e59cb9b205be08bef9770ee67f4915e2ad9','ba9e9934da3eb3c11e113e4d108e17db1b3fe40ff15b5a307dc8d157db049e7f')
$script=$script.Replace('6643f828cd571aa4a9ec04a7fd4b63099329fe678a1bf2e443b1053325319165','1bd96801f68aaad8453c48ab53eabce0d160020ffd461553d046dacc8088aa6f').Replace('result.testsRun==2','result.testsRun==1')
$script=$script.Replace('MCP experiment','Workflow experiment')
& ([scriptblock]::Create($script))
~~~

The second block of the same pinned recipe runs the fixture source checks. Mypy diagnoses the fixture against extracted package sources. It excludes upstream diagnostics and uses the same bundled typing_extensions stubs as MCP-48.

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$source=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/mcp-48/REPRODUCE.md")).Replace("`r`n","`n")
if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($source))) -ne '72197f6eab486260adb66b1ee523d430548c3d8aa90653cac8f0ad23de0947fb'){throw 'Unexpected launcher'}
$script=$source.Split('~~~powershell')[2].Split('~~~')[0]
$script=$script.Replace('evaluation.dependencies.test_mcp_closure','evaluation.dependencies.test_migration_routes').Replace('mcp-closure-46/wheels','workflow-54/wheels').Replace('mcp_qualification/probe','workflow_qualification/probe')
$script=$script.Replace('699f0cf7b494b443eb1d0851a06a5e59cb9b205be08bef9770ee67f4915e2ad9','ba9e9934da3eb3c11e113e4d108e17db1b3fe40ff15b5a307dc8d157db049e7f')
$script=$script.Replace('rg48-mypy','rg54-mypy')
& ([scriptblock]::Create($script))
if($LASTEXITCODE){throw 'Source checks failed'}
~~~
