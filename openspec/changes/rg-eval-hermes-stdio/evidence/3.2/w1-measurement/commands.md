# W1 measurement procedure

Use only with fresh explicit authorization. One attempt and no retry. This is diagnostic input for review only. It never substitutes for the W1 authorization inventory.

## Offline

Run Windows PowerShell 5.1 Pester against each matching Tests.ps1 with CodeCoverage on its helper for W1Measurement, W1Impersonation, W1Homes, W1Controls and WfpDiagnostic. Run the following in the existing Python environment with a temporary COVERAGE_FILE.

~~~text
python -I -B -m coverage run --branch -m unittest discover -s nexus/tests -p test_diagnostic_frame.py
python -I -B -m coverage report --include=*diagnostic_frame.py --fail-under=100 -m
python -I -B -m ruff check --no-cache nexus/tests/diagnostic_frame.py nexus/tests/test_diagnostic_frame.py
python -I -B -m ruff format --check --no-cache nexus/tests/diagnostic_frame.py nexus/tests/test_diagnostic_frame.py
python -I -B -m mypy --cache-dir=NUL nexus/tests/diagnostic_frame.py nexus/tests/test_diagnostic_frame.py
openspec validate rg-eval-hermes-stdio --strict
openspec validate --all --strict
~~~

Repeat the prior [control regressions](../w1-controls/commands.md) offline only. No export. Inspect the compact command as data and exercise the same compact helpers with synthetic script blocks.

## One guest

Reuse the reviewed w1-logon lifecycle with a fresh random tracked ID, nonce and distinct challenge. Verify tool version 0.8.114.0, no existing guests and no stale staging. Use 16384 MiB with networking, clipboard, vGPU, printer, audio input and video input disabled. Map only a new read-only challenge folder and a new empty writable report folder. Use one interactive marker as scheduling signal only. Verify marker identity before and after exact-ID shutdown. Guard directory identity. Require the owned desktop and a single ExistingLogin dispatch. Discard command streams. The outer supervisor checks ownership independently on exit and may stop only the tracked ID. Require zero guests and staging folders afterward. Preserve 20 s total startup including 10 s maximum request, then 5 s cleanup. Never launch a role, probe an endpoint or export policy.

Concatenate the pinned W1Homes, W1Impersonation and W1Measurement PowerShell functions in order, compacted with semicolons between statements. Use regex hex escapes for double quotes. Windows PowerShell runs without profiles, non-interactively with terminating errors. Pass these three script blocks to Get-W1Measurement. Substitute only a fresh 32-hex challenge and its SHA-256. No real challenge is recorded.

~~~powershell
{ $me=[Security.Principal.WindowsIdentity]::GetCurrent();$admin=([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);$sha=(Get-FileHash -LiteralPath (Get-Process -Id $PID).Path).Hash;$local=Get-LocalUser -Name WDAGUtilityAccount;if ($me.User.Value -ne $local.SID.Value -or (Get-Process -Id $PID).SessionId -le 0 -or $me.Name -ne ($env:COMPUTERNAME+'\WDAGUtilityAccount') -or $me.IsSystem -or -not $admin -or $env:USERNAME -ne 'WDAGUtilityAccount' -or $sha -ne '95CE2ACBC6CD9D7F4A22759D39A8D40FC2A53CEEECF068EF856849F0D2076961') {throw 'identity'}
    $root=Get-Item -Force -LiteralPath 'C:\RgIn'
    if (!$root.PSIsContainer -or ($root.Attributes -band 1024)) {return $false}
    $inputFile='C:\RgIn\run.txt'
    $items=@(Get-ChildItem -Force -LiteralPath $root.FullName)
    if ($items.Count -ne 1 -or $items[0].FullName -cne $inputFile -or $items[0].PSIsContainer -or ($items[0].Attributes -band 1024) -or $items[0].Length -ne 32) {return $false}
    try {
        [IO.File]::Open($inputFile,[IO.FileMode]::Open,[IO.FileAccess]::Write,[IO.FileShare]::ReadWrite).Dispose()
        return $false
    } catch [UnauthorizedAccessException] { }
    return ([IO.File]::ReadAllText($inputFile) -ceq 'RUN_TOKEN' -and (Get-FileHash -LiteralPath $inputFile).Hash -eq 'HASH_TOKEN')
} {
    $rows=& C:\Windows\System32\whoami.exe /priv /fo csv /nh 2>$null
    if ($LASTEXITCODE -ne 0) {throw 'stop'}
    $rows
} {
    $root=[IO.DirectoryInfo]::new('C:\Users')
    if (($root.Attributes -band 1040) -ne 16) {throw 'stop'}
    $seen=0
    foreach ($item in $root.EnumerateFileSystemInfos()) {
        $flags=[int]$item.Attributes
        if ($flags -eq -1) {throw 'stop'}
        if ($item.Name -notin 'All Users','Default','Default User','Public','WDAGUtilityAccount','desktop.ini') {
            $flags
            $seen++
            if ($seen -gt 32) {break}
        }
    }
}
~~~

Write the returned string as ASCII without BOM to the single pending inventory file. Require exclusive creation. Count every non-excluded entry, including unexpected regular files as unknown.

~~~powershell
$bytes=[Text.Encoding]::ASCII.GetBytes($frame);$stream=[IO.File]::Open('C:\RgOut\inventory.json',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);try {$stream.Write($bytes,0,$bytes.Length)} finally {$stream.Dispose()}
~~~

After guest disposal, confirm the marker again, remove it, use windows_isolation.read_report and require diagnostic_frame.validate on the resulting bytes. Never pass them to the authorization validator. Reject any missing, malformed or incomplete observation. Treat any unexpected home as blocking. Clean up only known regular single-link files and empty owned directories. Fail closed on discrepancies.
