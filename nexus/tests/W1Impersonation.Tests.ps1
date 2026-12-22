. "$PSScriptRoot/WfpDiagnostic.ps1"
. "$PSScriptRoot/W1Controls.ps1"
. "$PSScriptRoot/W1Impersonation.ps1"

Describe 'Synthetic privilege observation' {
    BeforeEach {
        $present = '"SeImpersonatePrivilege","label","Enabled"'
        $disabled = '"SeImpersonatePrivilege","label","Disabled"'
        $quota = '"SeIncreaseQuotaPrivilege","quota","Disabled"'
    }

    function Assert-Observation($Complete, $Rows, $Expected) {
        $output = @(Get-W1ImpersonationCode -Complete $Complete -Rows $Rows *>&1)
        $output.Count | Should Be 1
        ($output[0] -is [int]) | Should Be $true
        $output[0] | Should Be $Expected
    }

    It 'reports presence regardless of enablement and position' {
        Assert-Observation $true @($present) 10
        Assert-Observation $true @($quota,$disabled) 10
        Assert-Observation $true @($present,$quota) 10
    }

    It 'does not match the description, a longer name or a state' {
        Assert-Observation $true @($quota) 11
        Assert-Observation $true @('"SeOtherPrivilege","x, ""SeImpersonatePrivilege""","SeImpersonatePrivilege"') 11
        Assert-Observation $true @('"SeImpersonateOtherPrivilege","label","Enabled"') 11
    }

    It 'withholds conclusions on missing or incomplete observations' {
        Assert-Observation $null @($present) 12
        Assert-Observation $false @($present) 12
        Assert-Observation $false @($quota) 12
        Assert-Observation $true $null 12
        Assert-Observation $true @() 12
    }

    It 'rejects implicit conversions and invalid collection shapes' {
        Assert-Observation 1 @($present) 13
        Assert-Observation 'false' @($quota) 13
        Assert-Observation $true $present 13
        Assert-Observation $true (,@($present)) 13
        Assert-Observation $true ([int[,]]::new(0,0)) 13
        Assert-Observation $true ([array]::CreateInstance([string],[int[]]@(1),[int[]]@(1))) 13
        Assert-Observation $true @($present,$null) 13
        Assert-Observation $true @({ throw 'sentinel' }) 13
    }

    It 'rejects conflicting, repeated and malformed data even after a match' {
        Assert-Observation $true @($present,$disabled) 13
        Assert-Observation $true @($quota,$present,$quota) 13
        Assert-Observation $true @($present,'invalid') 13
        Assert-Observation $true @('"SeimpersonatePrivilege","label","Enabled"') 13
        Assert-Observation $true @('"SeOtherPrivilege","label",""') 13
        Assert-Observation $true @($present + [char]10) 13
        Assert-Observation $true @($quota.Replace('quota',[string][char]0)) 13
    }

    It 'withholds a definitive result for blank states' {
        Assert-Observation $true @($present.Replace('Enabled','   ')) 13
        Assert-Observation $true @($quota.Replace('Disabled',[string][char]160)) 13
    }

    It 'rejects line and paragraph separators in any field' {
        foreach ($n in 8232,8233) {
            Assert-Observation $true @($present.Replace('Enabled',[string][char]$n)) 13
            Assert-Observation $true @($quota.Replace('quota',[string][char]$n)) 13
        }
    }

    It 'does not depend on unrelated privileges under strict mode' {
        & {
            Set-StrictMode -Version Latest
            Assert-Observation $true @($present) 10
            Assert-Observation $true @($quota) 11
            Assert-Observation $true @($present,$quota) 10
        }
    }

    It 'applies the synthetic bounds to the underlying lengths' {
        $many = @(1..128 | ForEach-Object { '"SeTest' + $_ + 'Privilege","test","Disabled"' })
        Assert-Observation $true $many 11
        $many += $present
        Add-Member -InputObject $many -MemberType NoteProperty -Name LongLength -Value 1 -Force
        Assert-Observation $true $many 13
        $row = $present.Replace('label',('a' * (1024 - $present.Length + 5)))
        Assert-Observation $true @($row) 10
        $long = $row.Replace('Enabled','Disabled')
        Add-Member -InputObject $long -MemberType NoteProperty -Name Length -Value 1 -Force
        Assert-Observation $true @($long) 13
    }

    It 'preserves all four gate outcomes and the exact report for every observation' {
        $calls = @{ exports=0 }
        $readers = @{
            mapping={ $true }
            challenge={ 'match'; 'digest' }
            privileges={ $gateRows }
            interfaces={ 0 }
            routes={ 0 }
            occupancy={ 0 }
            homes={ $homeCount }
            inputs={ 1 }
            build={ 26100 }
            bfe={ 'Running' }
            firewall={ 'Running' }
            library={ $true }
        }
        $export = { $calls.exports++; 1 }
        $cases = @(
            @{ complete=$true; rows=@($present); code=10 }
            @{ complete=$true; rows=@($quota); code=11 }
            @{ complete=$false; rows=@($present); code=12 }
            @{ complete=$true; rows=@($present,$disabled); code=13 }
        )
        foreach ($primary in $false,$true) {
            $gateRows = @($quota)
            if ($primary) { $gateRows += '"SeAssignPrimaryTokenPrivilege","primary","Disabled"' }
            foreach ($homeCount in 0,1) {
                $baseline = Get-W1Inventory 'unused' { $true } $readers $export 'match' 'digest'
                $wire = $baseline | ConvertTo-Json -Compress
                $expected = [int]($primary -and !$homeCount)
                foreach ($case in $cases) {
                    $calls.exports = 0
                    Assert-Observation $case.complete $case.rows $case.code
                    $calls.exports | Should Be 0
                    $actual = Get-W1Inventory 'unused' { $true } $readers $export 'match' 'digest'
                    ($actual | ConvertTo-Json -Compress) | Should BeExactly $wire
                    $calls.exports | Should Be $expected
                    if (!$primary) { $actual.checks[2] | Should Be 4 }
                    if ($homeCount) { $actual.checks[6] | Should Be 2 }
                }
            }
        }
    }
}
