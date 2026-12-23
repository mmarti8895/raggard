function Get-W1ControlCode {
    param([string]$Name, [scriptblock]$Read, [string]$Challenge, [string]$Digest)

    $values = @(& $Read)
    if (!$values.Count) { return 3 }
    if ($Name -eq 'privileges') {
        $seen = @{}
        foreach ($line in $values) {
            if ($line -isnot [string] -or $line -cnotmatch '^"(Se[A-Za-z0-9]+Privilege)","(?:[^"]|"")*","[^"]+"$') { return 3 }
            if ($seen.ContainsKey($Matches[1])) { return 3 }
            $seen[$Matches[1]] = $true
        }
        $missing = [int](!$seen.SeAssignPrimaryTokenPrivilege) + 2 * [int](!$seen.SeIncreaseQuotaPrivilege)
        if ($missing) { return (3 + $missing) }
        return 1
    }
    $value = $values[0]
    if ($Name -eq 'challenge') {
        if ($values.Count -ne 2 -or $value -isnot [string] -or $values[1] -isnot [string]) { return 3 }
        $pass = $value -ceq $Challenge -and $values[1] -eq $Digest
    } elseif ($values.Count -ne 1) {
        return 3
    } elseif ($Name -in 'mapping','library') {
        if ($value -isnot [bool]) { return 3 }
        $pass = $value
    } elseif ($Name -in 'bfe','firewall') {
        if ($value -isnot [string] -or !$value) { return 3 }
        $pass = $value -ceq 'Running'
    } else {
        if ($value -isnot [int] -or $value -lt 0) { return 3 }
        $expected = 0
        if ($Name -eq 'inputs') { $expected = 1 }
        if ($Name -eq 'build') { $expected = 26100 }
        $pass = $value -eq $expected
    }
    if ($pass) { return 1 }
    return 2
}

function Get-W1Inventory {
    param($File, $Identity, $Readers, $Export, $Challenge, $Digest)

    $names = 'mapping','challenge','privileges','interfaces','routes','occupancy','homes','inputs','build','bfe','firewall','library'
    $codes = [int[]]::new($names.Count)
    $report = Get-WfpDiagnostic $File $Identity {
        for ($i = 0; $i -lt $names.Count; $i++) {
            $name = $names[$i]
            try {
                $codes[$i] = Get-W1ControlCode $name $Readers[$name] $Challenge $Digest
            } catch {
                $codes[$i] = 3
            }
        }
        if ($codes -ne 1) { return }
        return @(1,1)
    } $Export
    $report.checks = $codes
    return $report
}
