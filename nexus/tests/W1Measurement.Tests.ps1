. "$PSScriptRoot/W1Impersonation.ps1"
. "$PSScriptRoot/W1Homes.ps1"
. "$PSScriptRoot/W1Measurement.ps1"

Describe 'Non-authorizing interactive measurement' {
    BeforeEach {
        $valid = { $true }
        $primary = '"SeAssignPrimaryTokenPrivilege","primary","Disabled"'
        $quota = '"SeIncreaseQuotaPrivilege","quota","Disabled"'
        $target = '"SeImpersonatePrivilege","other","Enabled"'
        $rows = { $quota; $target }
        $entries = { 16 }
    }

    function Assert-Frame($expected) {
        $values = @(Get-W1Measurement $valid $rows $entries *>&1)
        $values.Count | Should Be 1
        ($values[0] -is [string]) | Should Be $true
        ($values[0] -ceq $expected) | Should Be $true
    }

    It 'requires exactly one verified identity before both reads' {
        $calls = @{ count=0 }
        $rows = { $calls.count++ }
        $entries = { $calls.count++ }
        foreach ($valid in @({ $false },{ 1 },{ $true; $true },{ throw 'private' })) {
            Assert-Frame '[0,0,0,0,0,0,0,0,0]'
        }
        $calls.count | Should Be 0
    }

    It 'separates both historical failures from impersonation presence' {
        Assert-Frame '[1,4,10,2,1,0,0,0,0]'
        $rows = { $quota }
        Assert-Frame '[1,4,11,2,1,0,0,0,0]'
        $entries = {}
        Assert-Frame '[1,4,11,1,0,0,0,0,0]'
    }

    It 'observes every privilege combination without admitting a role' {
        $rows = { $primary; $quota; $target }
        Assert-Frame '[1,1,10,2,1,0,0,0,0]'
        $rows = { $primary }
        Assert-Frame '[1,5,11,2,1,0,0,0,0]'
        $rows = { $target }
        Assert-Frame '[1,6,10,2,1,0,0,0,0]'
    }

    It 'discards truncated, duplicate and malformed privilege reads' {
        $rows = { $quota; $target; throw 'private' }
        Assert-Frame '[1,3,12,2,1,0,0,0,0]'
        $rows = {}
        Assert-Frame '[1,3,12,2,1,0,0,0,0]'
        $rows = { $quota; $quota }
        Assert-Frame '[1,3,13,2,1,0,0,0,0]'
        $rows = { $target; 'private' }
        Assert-Frame '[1,3,13,2,1,0,0,0,0]'
    }

    It 'rejects ambiguous assignment and quota spellings' {
        $rows = { $primary.Replace('Assign','ASSIGN'); $quota }
        Assert-Frame '[1,3,13,2,1,0,0,0,0]'
        $rows = { $primary; $quota.Replace('Increase','INCREASE') }
        Assert-Frame '[1,3,13,2,1,0,0,0,0]'
    }

    It 'discards partial metadata and preserves privilege observations' {
        $entries = { 16; throw 'private' }
        Assert-Frame '[1,4,10,3,0,0,0,0,0]'
        $entries = { @(16) * 33 }
        Assert-Frame '[1,4,10,3,0,0,0,0,1]'
        $entries = { 1040; 18; 16; 17 }
        Assert-Frame '[1,4,10,3,1,1,1,1,0]'
    }
}
