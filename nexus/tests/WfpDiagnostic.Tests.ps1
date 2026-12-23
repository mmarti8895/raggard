$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'WfpDiagnostic.ps1')

Describe 'W1 offline state' {
    BeforeEach {
        $state = Join-Path $TestDrive ([guid]::NewGuid().ToString('N'))
        $identityCheck = { $true }
        $controlCheck = { @(0,1) }
        $exportState = { 0 }
        $names = foreach ($role in 'AUTH_LISTEN','RESOURCE_ASSIGNMENT','AUTH_CONNECT','AUTH_RECV_ACCEPT') {
            foreach ($suffix in 'V4','V6') { 'FWPM_LAYER_ALE_'+$role+'_'+$suffix }
        }
        $items = ($names | ForEach-Object { '<item><layerKey>'+$_+'</layerKey></item>' }) -join ''
        $permit = '<item><layerKey>FWPM_LAYER_ALE_AUTH_CONNECT_V4</layerKey><flags><item>FWPM_FILTER_FLAG_CLEAR_ACTION_RIGHT</item></flags><action><type>FWP_ACTION_PERMIT</type></action></item>'
        $redirect = '<item><layerKey>FWPM_LAYER_ALE_CONNECT_REDIRECT_V4</layerKey><action><type>FWP_ACTION_CALLOUT_TERMINATING</type></action></item>'
        $body = '<wfpstate><layers>'+$items+'</layers><filters>'+$permit+$redirect+'</filters></wfpstate>'
    }

    function Inspect-State {
        Get-WfpDiagnostic $state $identityCheck $controlCheck $exportState
    }

    It 'gates identity before export' {
        $identityCheck = { $false }
        $r=Inspect-State
        $r.stage | Should Be 'identity'
        $r.identity | Should Be 0
    }

    It 'retains identity if controls fail' {
        $controlCheck = { throw 'synthetic private value' }
        $r=Inspect-State
        $r.stage | Should Be 'controls'
        $r.identity | Should Be 1
        $r.controls | Should Be 0
        ($r|ConvertTo-Json) | Should Not Match 'synthetic'
    }

    It 'rejects incomplete controls' {
        $controlCheck = { 1 }
        (Inspect-State).stage | Should Be 'controls'
    }

    It 'distinguishes a rejected native export' {
        $exportState = { 1 }
        $r=Inspect-State
        $r.stage | Should Be 'export'
        $r.controls | Should Be 1
        $r.primary | Should Be 0
        $r.quota | Should Be 1
    }

    It 'detects missing state and suffix mismatch' {
        $r=Inspect-State
        $r.stage | Should Be 'file'
        $r.detail | Should Be 1
        [IO.File]::WriteAllText($state+'.xml',$body)
        (Inspect-State).detail | Should Be 4
    }

    It 'rejects directories' {
        [void][IO.Directory]::CreateDirectory($state)
        (Inspect-State).detail | Should Be 2
    }

    It 'rejects empty and oversized input before reading' {
        $f=[IO.File]::Create($state)
        $f.Dispose()
        (Inspect-State).detail | Should Be 3
        $f=[IO.File]::OpenWrite($state)
        $f.SetLength(33554433)
        $f.Dispose()
        (Inspect-State).detail | Should Be 3
    }

    It 'separates malformed XML and prohibited DTDs from file errors' {
        foreach ($sample in '<bad','<!DOCTYPE x [<!ENTITY t "text">]><x>&t;</x>') {
            [IO.File]::WriteAllText($state,$sample)
            $r=Inspect-State
            $r.stage | Should Be 'xml'
            $r.detail | Should Be 1
            $r.bytes | Should BeGreaterThan 0
            $r.controls | Should Be 1
            (Test-Path $state) | Should Be $true
        }
    }

    It 'rejects missing and duplicate ALE layers' {
        foreach ($sample in $body.Replace($names[0],'other'),$body.Replace('</layers>',$items+'</layers>')) {
            [IO.File]::WriteAllText($state,$sample)
            (Inspect-State).stage | Should Be 'layers'
        }
    }

    It 'distinguishes missing or malformed filters' {
        foreach ($sample in $body.Replace($permit+$redirect,''),$body.Replace($permit,'<item/>')) {
            [IO.File]::WriteAllText($state,$sample)
            $r=Inspect-State
            $r.layers | Should Be 8
            $r.stage | Should Be 'filters'
        }
    }

    It 'refuses ambiguous permit counts' {
        foreach ($sample in $body.Replace('flags','ambiguous'),$body.Replace('action','missing'),$body.Replace('FWP_ACTION_PERMIT','UNKNOWN'),$body.Replace('FWPM_FILTER_FLAG_CLEAR_ACTION_RIGHT','UNKNOWN'),$body.Replace('FWPM_FILTER_FLAG_CLEAR_ACTION_RIGHT','32')) {
            [IO.File]::WriteAllText($state,$sample)
            $r=Inspect-State
            $r.stage | Should Be 'counts'
            $r.hard | Should Be -1
        }
    }

    It 'rejects unknown and duplicate sections' {
        foreach ($sample in $body.Replace('wfpstate','unrelated'),$body.Replace('</layers>','</layers><layers/>'),$body.Replace('</filters>','</filters><filters/>')) {
            [IO.File]::WriteAllText($state,$sample)
            (Inspect-State).stage | Should Not Be 'ok'
        }
    }

    It 'retains controls on a thrown export and hides the detail' {
        $exportState={ throw 'hidden' }
        $r=Inspect-State
        $r.stage | Should Be 'export'
        $r.controls | Should Be 1
        ($r|ConvertTo-Json) | Should Not Match 'hidden'
    }

    It 'reports bounded counts without returning state or identifiers' {
        [IO.File]::WriteAllText($state,$body,[Text.Encoding]::Unicode)
        $r=Inspect-State
        $r.stage | Should Be 'ok'
        $r.identity | Should Be 1
        $r.controls | Should Be 1
        $r.layers | Should Be 8
        $r.filters | Should Be 2
        $r.hard | Should Be 1
        $r.redirects | Should Be 1
        ($r|ConvertTo-Json) | Should Not Match 'FWPM|layerKey|current'
    }
}
