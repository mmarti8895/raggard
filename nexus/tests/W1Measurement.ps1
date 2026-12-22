function Get-W1Measurement {
    param([scriptblock]$IdentityCheck, [scriptblock]$Privileges, [scriptblock]$Homes)

    $ErrorActionPreference = 'Stop'
    $failed = '[0,0,0,0,0,0,0,0,0]'
    try {
        $verified = & $IdentityCheck
        if ($verified -isnot [bool] -or !$verified) { return $failed }
    } catch {
        return $failed
    }

    $rights = 3
    try {
        $lines = @(& $Privileges)
        $code = Get-W1ImpersonationCode $true $lines
        if ($code -in 10,11) {
            $pattern = '^"Se(AssignPrimaryToken|IncreaseQuota)Privilege",'
            if (($lines -imatch $pattern).Count -ne ($lines -cmatch $pattern).Count) { $code = 13 }
        }
        if ($code -in 10,11) {
            $missing = [int]!($lines -cmatch '^"SeAssignPrimaryTokenPrivilege",')
            $missing += 2 * [int]!($lines -cmatch '^"SeIncreaseQuotaPrivilege",')
            $rights = 1
            if ($missing) { $rights = 3 + $missing }
        }
    } catch {
        $code = 12
    }

    try {
        $summary = Measure-W1UnexpectedHome @(& $Homes)
    } catch {
        $summary = Measure-W1UnexpectedHome $null
    }
    $data = @(1,$rights,$code,$summary.status,$summary.ordinary,$summary.flagged,$summary.reparse,$summary.unknown,$summary.overflow)
    return '[' + ($data -join ',') + ']'
}
