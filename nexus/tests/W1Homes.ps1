function Measure-W1UnexpectedHome {
    param($Entries)

    $result = [ordered]@{
        status = 3
        ordinary = 0
        flagged = 0
        reparse = 0
        unknown = 0
        overflow = 0
    }
    if ($Entries -isnot [array] -or $Entries.psbase.Rank -ne 1 -or $Entries.psbase.GetLowerBound(0) -ne 0) {
        return $result
    }
    $length = $Entries.psbase.LongLength
    if ($length -gt 32) {
        $result.overflow = 1
        return $result
    }

    $flagged = [int][IO.FileAttributes]::Hidden -bor [int][IO.FileAttributes]::System
    $reparse = [int][IO.FileAttributes]::ReparsePoint
    $nonOptionalMask = -bnot ($flagged -bor $reparse)
    foreach ($flags in $Entries) {
        if ($flags -isnot [int] -or ($flags -band $nonOptionalMask) -ne [int][IO.FileAttributes]::Directory) {
            $result.unknown++
        } elseif ($flags -band $reparse) {
            $result.reparse++
        } elseif ($flags -band $flagged) {
            $result.flagged++
        } else {
            $result.ordinary++
        }
    }

    if ($length -eq 0) {
        $result.status = 1
    } elseif ($result.unknown -eq 0) {
        $result.status = 2
    }
    return $result
}
