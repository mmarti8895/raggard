# W1 read-only control inventory

This operator sheet extends the [logon procedure](../w1-logon/commands.md) and [rules diagnostic](../w1-rules/review.md). No change to guest or host policy. Never run the readers on the host. Only the lead may perform the authorized single run after independent review.

Use the existing local Windows Sandbox CLI with the version and empty-list guards from the logon procedure. The parent generates a fresh version 4 guest ID, independent 32-hex marker and challenge, verifies staging directory identities, and guards the supervisor timeout. The child waits for the desktop and the single metadata-only marker before exactly one ExistingLogin dispatch. Keep the disconnected 16 GiB configuration and six disabled features, the single read-only challenge and empty output mapping. No scripts staged. Send one inline command. Use absolute system PowerShell, no profile or interactive shell. Discard native management streams. The observer checks exact guest absence and staging disposal even after failure.

Keep the prior WFP helper, token checks (including pinned shell, local interactive admin and non-system identity), guest-only export and ASCII frame write. Inline W1Controls with whitespace compacted and regex quotes expressed as hex escapes. Supply Get-W1Inventory with the state location, identity block, reader table below, export block, per-run challenge and its SHA-256. The final frame is a flat WFP report plus checks. Each check runs under terminating errors. The only paths here are fixed guest inputs to the operator. No paths or identity values go in the report.

~~~powershell
$inputFile='C:\RgIn\run.txt'
$checkFile={
    $item=Get-Item -Force -LiteralPath $inputFile -ErrorAction Stop
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'entry' }
}
$readers=@{
    mapping={
        & $checkFile
        try {
            [IO.File]::Open($inputFile,[IO.FileMode]::Open,[IO.FileAccess]::Write,[IO.FileShare]::ReadWrite).Dispose()
            $false
        } catch [UnauthorizedAccessException] { $true }
    }
    challenge={
        & $checkFile
        $item=Get-Item -Force -LiteralPath $inputFile
        if ($item.Length -ne 32) { return 'invalid','invalid' }
        [IO.File]::ReadAllText($inputFile)
        (Get-FileHash -LiteralPath $inputFile).Hash
    }
    privileges={
        $rows=& C:\Windows\System32\whoami.exe /priv /fo csv /nh
        if ($LASTEXITCODE -ne 0) { throw 'privilege' }
        $rows
    }
    interfaces={
        @(Get-NetIPInterface -ErrorAction Stop | Where-Object { $_.InterfaceAlias -notlike 'Loopback*' -and $_.ConnectionState -eq 'Connected' }).Count
    }
    routes={
        @(Get-NetRoute -ErrorAction Stop | Where-Object { $_.InterfaceAlias -notlike 'Loopback*' }).Count
    }
    occupancy={
        $ip=[Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties()
        $used=@($ip.GetActiveTcpListeners()) + @($ip.GetActiveUdpListeners()) + @($ip.GetActiveTcpConnections().LocalEndPoint)
        @($used | Where-Object { $_.Port -eq 18181 }).Count + @(Get-NetTCPConnection -ErrorAction Stop | Where-Object { $_.LocalPort -eq 18181 }).Count
    }
    homes={
        @(Get-ChildItem -Directory -Force C:\Users | Where-Object { $_.Name -notin 'All Users','Default','Default User','Public','WDAGUtilityAccount','desktop.ini' }).Count
    }
    inputs={
        @(Get-ChildItem -Force C:\RgIn).Count
    }
    build={ [Environment]::OSVersion.Version.Build }
    bfe={ (Get-Service BFE).Status.ToString() }
    firewall={ (Get-Service MpsSvc).Status.ToString() }
    library={ Test-Path -LiteralPath C:\Windows\System32\fwpuclnt.dll -PathType Leaf }
}
~~~

After stopping the tracked guest, recheck staging and marker identities and allowed file set. Use the existing bounded reader and the new strict validator before retaining any observation. The host requires a valid report, stage ok, then the existing check_baseline. Every other result leaves W1 open. Use the original 20 s startup including command, 10 s command and 5 s cleanup budgets.

| Position from 1 | Observation required |
| --- | --- |
| 1 | Non-truncating write-open denied |
| 2 | Exact challenge and digest |
| 3 | Both launch privileges present in the token inventory |
| 4 | Zero connected non-loopback interfaces |
| 5 | Zero non-loopback routes |
| 6 | Zero owners on the reserved port across TCP and UDP |
| 7 | Zero unexpected home directories |
| 8 | Exactly one input |
| 9 | Reviewed OS build |
| 10, 11 | Both required services running, checked separately |
| 12 | Native library file present |

0 means unattempted before identity. 1 means pass. 2 means rejected value. 3 means inspection failed or malformed. Only privilege inventory can additionally report 4 for missing primary assignment, 5 for missing quota adjustment or 6 for both missing. Presence does not prove enabled privileges or the ability to launch a process. The export predicate requires twelve passes. No authority to attempt a role launch or to bind a socket.
