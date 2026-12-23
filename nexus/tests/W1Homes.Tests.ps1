. "$PSScriptRoot/W1Homes.ps1"
. "$PSScriptRoot/W1Controls.ps1"
. "$PSScriptRoot/WfpDiagnostic.ps1"

Describe 'Unexpected home metadata, synthetic only' {
    function Assert-Summary($Entries, $Expected) {
        $summary = Measure-W1UnexpectedHome -Entries $Entries
        ($summary.Keys -join ',') | Should Be 'status,ordinary,flagged,reparse,unknown,overflow'
        foreach ($count in $summary.Values) {
            ($count -is [int] -and $count -ge 0 -and $count -le 32) | Should Be $true
        }
        ($summary.Values -join ',') | Should Be $Expected
    }

    It 'distinguishes empty metadata from each nonempty class' {
        Assert-Summary @() '1,0,0,0,0,0'
        Assert-Summary @(16) '2,1,0,0,0,0'
        Assert-Summary @(18,20,22) '2,0,3,0,0,0'
        Assert-Summary @(1040,1042,1044,1046) '2,0,0,4,0,0'
    }

    It 'counts each entry once and drops order' {
        Assert-Summary @(18,16,1046,16) '2,2,1,1,0,0'
        Assert-Summary @(16,1046,16,18) '2,2,1,1,0,0'
    }

    It 'keeps unknown flags and bad types blocking without reflecting values' {
        $mixed = @(16,0,2,17,-1,$null,$true,'16',@{private='sentinel'},1042)
        Assert-Summary $mixed '3,1,0,1,8,0'
        Assert-Summary (,@(16)) '3,0,0,0,1,0'
    }

    It 'rejects missing or malformed collections' {
        Assert-Summary $null '3,0,0,0,0,0'
        Assert-Summary 'sentinel' '3,0,0,0,0,0'
        Assert-Summary ([array]::CreateInstance([int],[int[]]@(1),[int[]]@(1))) '3,0,0,0,0,0'
        Assert-Summary ([int[,]]::new(0,0)) '3,0,0,0,0,0'
    }

    It 'keeps a nonempty array blocking even with a shadowed length' {
        $one = @(16)
        Add-Member -InputObject $one -MemberType NoteProperty -Name Length -Value 0 -Force
        Assert-Summary $one '2,1,0,0,0,0'
    }

    It 'rejects a large vector with a shadowed size' {
        $large = @(16) * 33
        Add-Member -InputObject $large -MemberType NoteProperty -Name LongLength -Value 1 -Force
        Assert-Summary $large '3,0,0,0,0,1'
    }

    It 'rejects a multidimensional array with a shadowed rank' {
        $matrix = [int[,]]::new(0,0)
        Add-Member -InputObject $matrix -MemberType NoteProperty -Name Rank -Value 1 -Force
        Assert-Summary $matrix '3,0,0,0,0,0'
    }

    It 'withholds partial counts above the disclosure cap' {
        Assert-Summary (@(16) * 32) '2,32,0,0,0,0'
        Assert-Summary (@(16) * 33) '3,0,0,0,0,1'
    }

    It 'blocks each rejection alone and together on the existing control surface' {
        $calls = @{ exports=0 }
        $readers = @{
            mapping={ $true }
            challenge={ 'match'; 'digest' }
            privileges={
                if ($primary) { '"SeAssignPrimaryTokenPrivilege","primary","Disabled"' }
                '"SeIncreaseQuotaPrivilege","quota","Disabled"'
            }
            interfaces={ 0 }
            routes={ 0 }
            occupancy={ 0 }
            homes={ $entries.Length }
            inputs={ 1 }
            build={ 26100 }
            bfe={ 'Running' }
            firewall={ 'Running' }
            library={ $true }
        }
        $export = { $calls.exports++; 1 }
        foreach ($primary in $false,$true) {
            foreach ($entries in @(@(),@(16),@(18),@(1040),@(0),(@(16) * 33))) {
                $summary = Measure-W1UnexpectedHome -Entries $entries
                $frame = Get-W1Inventory 'unused' { $true } $readers $export 'match' 'digest'
                $expected = if ($primary) { 1 } else { 4 }
                $frame.checks[2] | Should Be $expected
                if ($entries.Length) {
                    ($summary.status -in 2,3) | Should Be $true
                    $frame.checks[6] | Should Be 2
                } else {
                    $summary.status | Should Be 1
                    $frame.checks[6] | Should Be 1
                }
                if ($primary -and !$entries.Length) {
                    $frame.stage | Should Be 'export'
                } else {
                    $frame.stage | Should Be 'controls'
                }
            }
        }
        $calls.exports | Should Be 1
    }
}
