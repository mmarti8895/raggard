"""Read-only trusted L1 inventory, never an authorization for network use."""

import ctypes
import os
import platform
import re
from pathlib import Path

NAMESPACES = ("user", "mnt", "pid", "net")
TOOLS = ("nft", "iptables", "ip6tables", "bpftool")


def inventory(lsm: str, tools: str, *parents: str) -> dict[str, object]:
    machine = platform.uname()
    if (machine.machine, machine.release) != (
        "x86_64",
        "6.6.87.2-microsoft-standard-WSL2",
    ):
        raise ValueError("Unexpected WSL kernel")
    if not re.fullmatch(r"[a-z0-9_]+(?:,[a-z0-9_]+)*", lsm[:256]) or len(lsm) > 256:
        raise ValueError("Invalid active LSM list")
    if not re.fullmatch("[01]{4}", tools):
        raise ValueError("Invalid tool inventory")
    if set(os.listdir("/")) != {"proc", "usr", "lib", "lib64"}:
        raise ValueError("Unexpected private root")
    for name, old in zip(NAMESPACES, parents, strict=True):
        current = os.readlink(f"/proc/self/ns/{name}")
        pattern = rf"{name}:\[[0-9]+\]"
        if not (
            re.fullmatch(pattern, old)
            and re.fullmatch(pattern, current)
            and old != current
        ):
            raise ValueError("Expected fresh namespaces")
    for fd in (1, 2):
        if not re.fullmatch(r"pipe:\[[0-9]+\]", os.readlink(f"/proc/self/fd/{fd}")):
            raise ValueError("Unexpected descriptor")

    status = dict(
        line.split(":\t", 1)
        for line in Path("/proc/self/status").read_text().splitlines()
        if ":\t" in line
    )
    required = dict.fromkeys(
        ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"), "0" * 16
    )
    required.update(Pid="1", NoNewPrivs="1")
    if not required.items() <= status.items() or status.get("Seccomp") not in (
        "0",
        "2",
    ):
        raise ValueError("Missing privilege drop or seccomp state")
    rows = Path("/proc/net/dev").read_text().splitlines()
    if len(rows) != 3 or rows[2].split() != ["lo:"] + ["0"] * 16:
        raise ValueError("Expected idle loopback only")
    for table, header in (("route", "Iface"), ("tcp", "sl"), ("tcp6", "sl")):
        rows = Path("/proc/net", table).read_text().splitlines()
        if table == "route" and not rows:
            continue
        if len(rows) != 1 or rows[0].split()[:1] != [header]:
            raise ValueError("Expected empty kernel network table")
    # Linux may expose a null reject route per table even with loopback down.
    for row in Path("/proc/net/ipv6_route").read_text().splitlines():
        if not re.fullmatch(
            r"0{32} 00 0{32} 00 0{32} ffffffff [0-9a-f]{8} [0-9a-f]{8} 00[02]00200\s+lo",
            row,
        ):
            raise ValueError("Unexpected IPv6 route")
    cgroups = Path("/proc/self/cgroup").read_text()
    # x86_64 landlock_create_ruleset(NULL, 0, LANDLOCK_CREATE_RULESET_VERSION).
    abi = ctypes.CDLL(None).syscall(444, None, 0, 1)
    return {
        "kernel": machine.release,
        "machine": machine.machine,
        "landlock": abi if abi > 0 else None,
        "seccomp": int(status["Seccomp"]),
        "lsm": lsm,
        "cgroup_v2": bool(re.search("^0::/", cgroups, re.MULTILINE)),
        "delegation": "unknown",
        "tools": [name for name, flag in zip(TOOLS, tools, strict=True) if flag == "1"],
        "binding": False,
        "pid": 1,
        "new_namespaces": 4,
        "capabilities": 0,
        "no_new_privs": 1,
        "lo_only_idle": True,
        "tcp_entries": 0,
    }
