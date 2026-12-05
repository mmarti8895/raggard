"""Process-local persistence controls for one bounded Linux OAuth evaluation.

Call inside the final child before receiving credentials; exit on failure.
Do not fork/exec, unlock memory, or change process identity afterward. These
controls do not promise Python zeroization or resistance to privileged host
access, kernel/firmware dumps, or future host hibernation configuration changes.
"""

import ctypes
from pathlib import Path
import sys


def protect_process() -> dict[str, int | bool]:
    """Require effective dump and swap controls; return only nonsecret evidence.

The resume check proves only that no resume device is configured at this instant.
No host-wide setting is changed, and no failure allows credentials to proceed.
"""
    try:
        if sys.platform != "linux":
            raise RuntimeError
        import resource

        if Path("/sys/power/resume").read_text(encoding="ascii").strip() != "0:0":
            raise RuntimeError

        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        core_limits = resource.getrlimit(resource.RLIMIT_CORE)
        if core_limits != (0, 0):
            raise RuntimeError

        libc = ctypes.CDLL(None, use_errno=True)
        libc.prctl.argtypes = [ctypes.c_int] + [ctypes.c_ulong] * 4
        libc.prctl.restype = ctypes.c_int
        libc.mlockall.argtypes = [ctypes.c_int]
        libc.mlockall.restype = ctypes.c_int
        if libc.prctl(4, 0, 0, 0, 0) != 0:  # PR_SET_DUMPABLE
            raise RuntimeError
        dumpable = libc.prctl(3, 0, 0, 0, 0)  # PR_GET_DUMPABLE
        if dumpable != 0:
            raise RuntimeError
        if libc.mlockall(1 | 2) != 0:  # MCL_CURRENT | MCL_FUTURE
            raise RuntimeError

        accounting = [
            line.split()
            for line in Path("/proc/self/status").read_text(encoding="ascii").splitlines()
            if line.startswith("VmLck:")
        ]
        if len(accounting) != 1 or len(accounting[0]) != 3 or accounting[0][2] != "kB":
            raise RuntimeError
        locked_kib = int(accounting[0][1])
        if locked_kib <= 0:
            raise RuntimeError
        return {
            "core_soft_limit": core_limits[0],
            "core_hard_limit": core_limits[1],
            "dumpable": dumpable,
            "locked_kib": locked_kib,
            "resume_device_configured": False,
        }
    except Exception:
        raise RuntimeError("Credential memory protection unavailable.") from None
