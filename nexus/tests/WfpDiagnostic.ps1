function Get-WfpDiagnostic {
    param([string]$State, [scriptblock]$IdentityCheck, [scriptblock]$ControlCheck, [scriptblock]$ExportState)

    $ErrorActionPreference = 'Stop'
    $r = [ordered]@{
        stage='identity'; detail=0; identity=0; controls=0; primary=-1; quota=-1
        bytes=0; layers=0; filters=0; hard=-1; redirects=-1
    }
    try {
        $identity = & $IdentityCheck
        if ($identity -isnot [bool] -or !$identity) { return $r }
        $r.identity = 1
        $r.stage = 'controls'
        $rights = @(& $ControlCheck)
        if ($rights.Count -ne 2 -or $rights[0] -isnot [int] -or $rights[1] -isnot [int] -or
            $rights[0] -notin 0,1 -or $rights[1] -notin 0,1) { return $r }
        $r.primary = $rights[0]
        $r.quota = $rights[1]
        $r.controls = 1

        $r.stage = 'export'
        $exitCode = & $ExportState
        if ($exitCode -isnot [int] -or $exitCode -ne 0) { return $r }
        $r.stage = 'file'
        if (!(Test-Path -LiteralPath $State)) {
            $r.detail = 1
            if ([IO.File]::Exists($State+'.xml')) { $r.detail = 4 }
            return $r
        }
        $entry = Get-Item -Force -LiteralPath $State
        if ($entry.PSIsContainer -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            $r.detail = 2
            return $r
        }

        $limit = 33554432
        $stream = [IO.File]::Open($State,'Open','Read','None')
        try {
            if ($stream.Length -lt 1 -or $stream.Length -gt $limit) {
                $r.detail = 3
                return $r
            }
            $r.bytes = $stream.Length
            $r.stage = 'xml'
            $settings = [Xml.XmlReaderSettings]::new()
            $settings.XmlResolver = $null
            $settings.DtdProcessing = 'Prohibit'
            $settings.MaxCharactersInDocument = $limit
            $reader = [Xml.XmlReader]::Create($stream,$settings)
            try {
                $doc = [Xml.XmlDocument]::new()
                $doc.XmlResolver = $null
                $doc.Load($reader)
            } catch [Xml.XmlException] {
                $r.detail = 1
                return $r
            } finally {
                $reader.Dispose()
            }
        } finally {
            $stream.Dispose()
        }

        $r.stage = 'layers'
        if ($doc.DocumentElement.Name -ne 'wfpstate' -or $doc.SelectNodes('/*/layers').Count -ne 1) { return $r }
        $pattern = '^FWPM_LAYER_ALE_(RESOURCE_ASSIGNMENT|AUTH_LISTEN|AUTH_CONNECT|AUTH_RECV_ACCEPT)_V[46]$'
        $seen = @{}
        foreach ($key in $doc.SelectNodes('/*/layers/item/layerKey')) {
            $name = $key.InnerText.Trim()
            if ($name -cmatch $pattern) {
                if ($seen.ContainsKey($name)) { return $r }
                $seen[$name] = 1
                $r.layers++
            }
        }
        if ($r.layers -ne 8) { return $r }

        $r.stage = 'filters'
        if ($doc.SelectNodes('/*/filters').Count -ne 1) { return $r }
        $filters = $doc.SelectNodes('/*/filters/item')
        if ($filters.Count -lt 1 -or $filters.Count -gt 999999) { return $r }
        $r.filters = $filters.Count
        if ($doc.SelectSingleNode('/*/filters/item[count(layerKey)!=1 or not(normalize-space(layerKey))]')) { return $r }

        $r.stage = 'counts'
        $hard = 0
        $redirects = 0
        foreach ($item in $filters) {
            $name = $item.SelectSingleNode('layerKey').InnerText.Trim()
            if ($name -cmatch '^FWPM_LAYER_ALE_(BIND|CONNECT)_REDIRECT_V[46]$') { $redirects++ }
            if ($name -cmatch $pattern) {
                $types = $item.SelectNodes('action/type')
                if ($types.Count -ne 1 -or $types[0].InnerText.Trim() -cnotmatch '^FWP_ACTION_(PERMIT|BLOCK|CALLOUT_(UNKNOWN|INSPECTION|TERMINATING))$') { return $r }
                if ($types[0].InnerText.Trim() -ceq 'FWP_ACTION_PERMIT') {
                    $flags = $item.SelectNodes('flags')
                    if ($flags.Count -ne 1 -or $flags[0].InnerText.Trim() -cnotmatch '^(FWPM_FILTER_FLAG_[A-Z_\s]+)?$') { return $r }
                    if ($flags[0].InnerText -match 'CLEAR_ACTION_RIGHT') { $hard++ }
                }
            }
        }
        $r.hard = $hard
        $r.redirects = $redirects
        $r.stage = 'ok'
    } catch {
        return $r
    }
    return $r
}
