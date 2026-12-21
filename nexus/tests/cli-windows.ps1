# Run in both Windows PowerShell and PowerShell 7 from a Windows checkout.
Set-StrictMode -Version Latest
$launcher = Join-Path $PSScriptRoot '..\..\raggard.ps1'
$catalog = Join-Path $PSScriptRoot '..\example.json'
foreach ($question in @('"RAGFlow"', '"Optional graph"', 'R&D', 'R & D', '"R & D"')) {
    $result = & $launcher query $question --catalog $catalog --source requirements --json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0) { throw 'Query failed.' }
    $exact = $result.warnings[0] -match 'exact phrase'
    if ($question.StartsWith('"') -ne $exact) { throw 'Changed query semantics.' }
}
& $launcher query '' 'fallback' --catalog $catalog --source requirements --json 2>$null
if ($LASTEXITCODE -ne 2) { throw 'Lost an empty argument.' }

$originalPath = $env:Path
try {
    $env:Path = ''
    & $launcher --help 2>$null
    if ($LASTEXITCODE -ne 4) { throw 'Missing Node was not reported.' }
} finally {
    $env:Path = $originalPath
}
Write-Output 'PowerShell launcher passed.'
