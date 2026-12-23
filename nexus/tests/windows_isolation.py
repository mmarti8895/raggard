"""No-network checks for a disposable Windows Sandbox rehearsal."""

import json
import re
import stat
import subprocess
import threading
import uuid
from collections.abc import Callable
from pathlib import Path

SHELL = "95CE2ACBC6CD9D7F4A22759D39A8D40FC2A53CEEECF068EF856849F0D2076961"


def check_inventory(
    raw: bytes, run: str, digest: str, elapsed: float
) -> dict[str, object]:
    check_phase("startup", elapsed)
    if len(raw) > 2048:
        raise ValueError("Inventory outside budget")
    if not re.fullmatch("[0-9a-f]{32}", run) or not re.fullmatch(
        "[0-9a-f]{64}", digest
    ):
        raise ValueError("Invalid expected identity")
    required = {
        "run": run,
        "digest": digest,
        "shell": SHELL,
        "login": "WDAGUtilityAccount",
        "build": "26100",
        "admin": True,
        "readOnly": True,
        "inputs": 1,
        "external": 0,
        "routes": 0,
        "occupied": 0,
        "home": False,
        "bfe": "Running",
        "firewall": "Running",
        "wfp": True,
    }
    pairs = json.loads(raw.decode("ascii"), object_pairs_hook=tuple)
    if not isinstance(pairs, tuple) or len(pairs) != len(required) + 1:
        raise ValueError("Incomplete inventory")
    baseline = ""
    for key, value in pairs:
        if (
            key == "baseline"
            and isinstance(value, str)
            and re.fullmatch("[0-8]/[0-9]{1,6}/[0-9]{1,6}/[01]/[01]", value)
        ):
            baseline = value
            continue
        expected = required.pop(key, None)
        if expected is None or type(value) is not type(expected) or value != expected:
            raise ValueError("Guest identity or containment mismatch")
    if required:
        raise ValueError("Missing guard fields")
    layers, hard, redirects, primary, quota = map(int, baseline.split("/"))
    return {
        "layers": layers,
        "hard": hard,
        "redirects": redirects,
        "primary": bool(primary),
        "quota": bool(quota),
    }


def allowed(
    role: str, app: str, action: str, address: str, port: int, protocol: str
) -> bool:
    """Model endpoint exceptions only. This never authorizes socket use."""
    return (
        type(port) is int
        and (protocol, address, port) == ("tcp4", "127.0.0.1", 18181)
        and (role, app, action)
        in {
            ("client", "client.exe", "connect"),
            ("server", "server.exe", "assign"),
            ("server", "server.exe", "listen"),
            ("server", "server.exe", "accept"),
        }
    )


def read_report(folder: Path) -> bytes:
    """Only read after the guest has lost access to the output directory."""
    path = folder / "inventory.json"
    if list(folder.iterdir()) != [path]:
        raise ValueError("Unexpected Sandbox output")
    info = path.lstat()
    if (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        or not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or info.st_size > 2048
    ):
        raise ValueError("Unsafe Sandbox report")
    with path.open("rb") as stream:
        return stream.read(2049)


def check_phase(phase: str, elapsed: float) -> None:
    if not 0 <= elapsed < {"startup": 20, "request": 10, "cleanup": 5}[phase]:
        raise ValueError("Invalid rehearsal duration")


def check_baseline(observed: dict[str, object]) -> None:
    """Gate the CreateProcessAsUser job path and flag unresolved ALE conflicts."""
    expected = {"layers": 8, "hard": 0, "redirects": 0, "primary": True, "quota": True}
    if observed != expected or any(
        type(observed[k]) is not type(value) for k, value in expected.items()
    ):
        raise ValueError("Unverified guest launch rights or WFP baseline")


def _check_owner(owner: str, remaining: float) -> None:
    if str(uuid.UUID(owner, version=4)) != owner or not 0 < remaining <= 20:
        raise ValueError("Invalid guest or time budget")


def _manage(executable: str, operation: str, owner: str, remaining: float) -> None:
    _check_owner(owner, remaining)
    subprocess.run(
        [executable, operation, "--id", owner, "--raw"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=remaining,
        check=True,
        creationflags=0x08000000,
    )


def desktop(executable: str, owner: str, remaining: float) -> None:
    _manage(executable, "connect", owner, remaining)


def guarded_inventory(
    executable: str, owner: str, remaining: float, action: Callable[[], object]
) -> object:
    """Only after matching the fresh ID returned by Sandbox against the owned ID."""
    _check_owner(owner, remaining)
    lock = threading.Lock()
    stopped = False
    failure = None

    def stop() -> None:
        nonlocal stopped, failure
        with lock:
            if stopped:
                return
            stopped = True
            try:
                _manage(executable, "stop", owner, 4)
            except (OSError, subprocess.SubprocessError) as exc:
                failure = exc

    timer = threading.Timer(remaining, stop)
    timer.start()
    try:
        result = action()
        if stopped:
            raise TimeoutError("Report outlived watchdog")
        return result
    finally:
        stop()
        timer.cancel()
        timer.join(5)
        if failure is not None:
            raise failure
