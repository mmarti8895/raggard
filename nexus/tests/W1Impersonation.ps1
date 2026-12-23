function Get-W1ImpersonationCode {
    param($Complete, $Rows)

    if ($null -eq $Complete) { return 12 }
    if ($Complete -isnot [bool]) { return 13 }
    if (!$Complete -or $null -eq $Rows) { return 12 }
    if ($Rows -isnot [array] -or $Rows.psbase.Rank -ne 1 -or $Rows.psbase.GetLowerBound(0) -ne 0) {
        return 13
    }
    $count = $Rows.psbase.LongLength
    if (!$count) { return 12 }
    if ($count -gt 128) { return 13 }

    $target = 'SeImpersonatePrivilege'
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($row in $Rows) {
        if ($row -isnot [string] -or $row.psbase.Length -gt 1024 -or $row -match '[\p{Cc}\p{Zl}\p{Zp}]') {
            return 13
        }
        if ($row -cnotmatch '\A"(Se[A-Za-z0-9]+Privilege)","(?:[^"]|"")*","([^"]+)"\z') {
            return 13
        }
        $name = $Matches[1]
        if ([string]::IsNullOrWhiteSpace($Matches[2]) -or !$seen.Add($name)) { return 13 }
        if ([string]::Equals($name, $target, [StringComparison]::OrdinalIgnoreCase) -and $name -cne $target) {
            return 13
        }
    }
    if ($seen.Contains($target)) { return 10 }
    return 11
}
