. "$PSScriptRoot/WfpDiagnostic.ps1"
. "$PSScriptRoot/W1Controls.ps1"

Describe 'Interactive inventory' {
    BeforeEach {
        $stateFile = Join-Path $TestDrive 'absent'
        $calls = @{ export=0; reads=0 }
        $token = { $true }
        $export = { $calls.export++; 0 }
        $readers = @{
            mapping={ $calls.reads++; $true }
            challenge={ 'match'; 'digest' }
            privileges={ '"SeAssignPrimaryTokenPrivilege","primary","Disabled"'; '"SeIncreaseQuotaPrivilege","quota","Disabled"' }
            interfaces={ 0 }
            routes={ 0 }
            occupancy={ 0 }
            homes={ 0 }
            inputs={ 1 }
            build={ 26100 }
            bfe={ 'Running' }
            firewall={ 'Running' }
            library={ $true }
        }
    }

    function Invoke-Case {
        Get-W1Inventory $stateFile $token $readers $export 'match' 'digest'
    }

    It 'does not inspect or export before valid identity' {
        $token = { $false }
        $frame = Invoke-Case
        $frame.stage | Should Be 'identity'
        ($frame.checks -join '') | Should Be '000000000000'
        $calls.reads | Should Be 0
        $calls.export | Should Be 0
    }

    It 'accepts each prerequisite then preserves the next file failure' {
        $frame = Invoke-Case
        $frame.stage | Should Be 'file'
        $frame.detail | Should Be 1
        ($frame.checks -join '') | Should Be '111111111111'
        $frame.primary | Should Be 1
        $frame.quota | Should Be 1
        $calls.export | Should Be 1
    }

    It 'separates every rejection from inspection errors without exporting' {
        $names = 'mapping','challenge','privileges','interfaces','routes','occupancy','homes','inputs','build','bfe','firewall','library'
        $bad = { $false },{ 'wrong'; 'digest' },{ '"SeOtherPrivilege","other","Enabled"' },{ 1 },{ 3 },{ 1 },{ 2 },{ 2 },{ 0 },{ 'Stopped' },{ 'Stopped' },{ $false }
        foreach ($i in 0..11) {
            $name = $names[$i]
            $prior = $readers[$name]
            foreach ($fault in @($bad[$i],{ throw 'sensitive' },{ $null },{ return },{ 1;2;3 })) {
                $readers[$name] = $fault
                $frame = Invoke-Case
                $expected = @(1) * 12
                $expected[$i] = if ($fault -ne $bad[$i]) { 3 } elseif ($i -eq 2) { 6 } else { 2 }
                ($frame.checks -join '') | Should Be ($expected -join '')
                $frame.stage | Should Be 'controls'
                $frame.identity | Should Be 1
                $frame.controls | Should Be 0
                ($frame | ConvertTo-Json -Compress) | Should Not Match 'sensitive|wrong|SeOther'
                $readers[$name] = $prior
            }
        }
        $calls.export | Should Be 0
    }

    It 'retains simultaneous failures and later passes' {
        $readers.challenge = { 'match'; 'mismatch' }
        $readers.routes = { throw 'sensitive' }
        $readers.privileges = { '"SeIncreaseQuotaPrivilege","primary","Enabled"' }
        $frame = Invoke-Case
        ($frame.checks -join '') | Should Be '124131111111'
        $readers.privileges = { '"SeAssignPrimaryTokenPrivilege","quota","Enabled"' }
        ((Invoke-Case).checks -join '') | Should Be '125131111111'
        $calls.export | Should Be 0
    }

    It 'rejects malformed inventories and mistyped observations' {
        $readers.privileges = { 'SeAssignPrimaryTokenPrivilege SeIncreaseQuotaPrivilege' }
        $readers.challenge = { 1; 'digest' }
        $readers.mapping = { 1 }
        $readers.interfaces = { -1 }
        $readers.routes = { '0' }
        $readers.bfe = { $true }
        ((Invoke-Case).checks -join '') | Should Be '333331111311'
        $readers.privileges = { '"SeOtherPrivilege","one","Enabled"'; '"SeOtherPrivilege","two","Enabled"' }
        (Invoke-Case).checks[2] | Should Be 3
        $calls.export | Should Be 0
    }
}
