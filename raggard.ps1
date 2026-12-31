$node = Get-Command node.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $node) {
    [Console]::Error.WriteLine("Install Node.js 24 or newer and retry.")
    exit 4
}
$forward = $args
$mode = Get-Variable PSNativeCommandArgumentPassing -ValueOnly -ErrorAction SilentlyContinue
if (-not $mode -or $mode -eq 'Legacy') {
    # Legacy PowerShell drops empty fields and consumes literal quotes before Node sees them.
    $forward = @(foreach ($item in $args) {
        $escaped = [string]$item -replace '(\\*)"', '$1$1""' -replace '(\\+)$', '$1$1'
        '"' + $escaped + '"'
    })
}
& $node.Source (Join-Path $PSScriptRoot "nexus/cli.mjs") @forward
exit $LASTEXITCODE
