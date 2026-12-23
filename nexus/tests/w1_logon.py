"""Offline W1 scheduling around one separately owned Sandbox."""

import re
from collections.abc import Callable

Marker = tuple[int, int, int]


def logon_command(nonce: str) -> str:
    if not re.fullmatch("[0-9a-f]{32}", nonce):
        raise ValueError("Invalid logon nonce")
    return (
        r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe "
        '-NoLogo -NoProfile -NonInteractive -Command "'
        "$ErrorActionPreference='Stop';"
        "$me=[Security.Principal.WindowsIdentity]::GetCurrent();"
        r"if($me.IsSystem -or $me.Name -ne ($env:COMPUTERNAME+'\WDAGUtilityAccount') "
        "-or (Get-Process -Id $PID).SessionId -le 0){exit 1};"
        rf"[IO.File]::Open('C:\RgOut\ready-{nonce}',"
        '[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None).Dispose()"'
    )


def schedule(
    started: float,
    observe: Callable[[], Marker | None],
    dispatch: Callable[[float], None],
    clock: Callable[[], float],
    pause: Callable[[float], object],
) -> Marker:
    deadline = started + 20
    while clock() < deadline:
        marker = observe()
        observed_at = clock()
        left = deadline - observed_at
        if left <= 0:
            break
        if marker is None:
            pause(min(0.05, left))
            continue
        budget = min(10.0, left)
        dispatch(budget)
        if clock() >= min(deadline, observed_at + budget):
            raise TimeoutError("Inventory exceeded its budget")
        return marker
    raise TimeoutError("No valid logon marker within startup budget")


def confirm(first: Marker, final: Marker | None) -> None:
    if first != final:
        raise ValueError("Logon marker changed before disposal")
