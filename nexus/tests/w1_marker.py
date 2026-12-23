"""Observe one untrusted Sandbox logon signal without opening guest files."""

import os
import re
import stat
from itertools import islice
from pathlib import Path


def _regular(path: Path, earliest_ns: int) -> os.stat_result:
    info = path.lstat()
    if (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        or not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or info.st_ctime_ns < earliest_ns
    ):
        raise ValueError("Unsafe or stale W1 output")
    return info


def observe(
    folder: Path, nonce: str, earliest_ns: int, *, final: bool = False
) -> tuple[int, int, int] | None:
    if not re.fullmatch("[0-9a-f]{32}", nonce):
        raise ValueError("Invalid W1 nonce")
    marker = "ready-" + nonce
    with os.scandir(folder) as entries:
        names = {entry.name for entry in islice(entries, 3)}
    if not final and not names:
        return None
    if names != ({marker, "inventory.json"} if final else {marker}):
        raise ValueError("Unexpected W1 output set")
    info = _regular(folder / marker, earliest_ns)
    if info.st_size != 0:
        raise ValueError("Nonempty W1 marker")
    if (
        final
        and not 1 <= _regular(folder / "inventory.json", earliest_ns).st_size <= 2048
    ):
        raise ValueError("Invalid W1 inventory size")
    return info.st_dev, info.st_ino, info.st_ctime_ns
