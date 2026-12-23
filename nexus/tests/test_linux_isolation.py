import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

inventory = runpy.run_path(str(Path(__file__).with_name("linux_isolation.py")))[
    "inventory"
]
KERNEL = "6.6.87.2-microsoft-standard-WSL2"
CAPS = ["CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"]
STATUS = "Pid:\t1\nNoNewPrivs:\t1\nSeccomp:\t0\n" + "".join(
    key + ":\t0000000000000000\n" for key in CAPS
)
LO = "lo: " + "0 " * 16
NS = ["user", "mnt", "pid", "net"]


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.args = ["unknown", "0000"] + [f"{n}:[1]" for n in NS]
        self.paths = {
            "proc/self/status": STATUS,
            "proc/net/dev": "Inter-|\n face |\n" + LO,
            "proc/net/route": "Iface Destination\n",
            "proc/net/ipv6_route": "",
            "proc/net/tcp": "sl local_address\n",
            "proc/net/tcp6": "sl local_address\n",
            "proc/self/cgroup": "0::/private\n",
        }
        self.links = {f"proc/self/ns/{n}": f"{n}:[2]" for n in NS}
        self.links.update({f"proc/self/fd/{fd}": "pipe:[9]" for fd in (1, 2)})
        self.machine = SimpleNamespace(release=KERNEL, machine="x86_64")
        self.kernel = Mock()
        self.kernel.syscall.return_value = 3
        self.entries = ["proc", "usr", "lib", "lib64"]

    def observe(self):
        with (
            patch("platform.uname", return_value=self.machine),
            patch("ctypes.CDLL", return_value=self.kernel),
            patch("os.listdir", return_value=self.entries),
            patch("os.readlink", side_effect=lambda name: self.links[name.lstrip("/")]),
            patch(
                "pathlib.Path.read_text",
                lambda path: self.paths[path.as_posix().lstrip("/")],
            ),
        ):
            return inventory(*self.args)

    def test_records_abi_without_releasing_a_role(self):
        result = self.observe()
        self.kernel.syscall.assert_called_once_with(444, None, 0, 1)
        self.assertEqual(
            result,
            {
                "kernel": KERNEL,
                "machine": "x86_64",
                "landlock": 3,
                "seccomp": 0,
                "lsm": "unknown",
                "cgroup_v2": True,
                "delegation": "unknown",
                "tools": [],
                "binding": False,
                "pid": 1,
                "new_namespaces": 4,
                "capabilities": 0,
                "no_new_privs": 1,
                "lo_only_idle": True,
                "tcp_entries": 0,
            },
        )

    def test_newer_kernel_capability_alone_is_insufficient(self):
        self.args[:2] = ["landlock,yama,bpf", "1001"]
        self.kernel.syscall.return_value = 7
        self.paths["proc/self/status"] = STATUS.replace("Seccomp:\t0", "Seccomp:\t2")
        result = self.observe()
        self.assertIn("lsm", result)
        self.assertEqual(result["lsm"], "landlock,yama,bpf")
        self.assertEqual(result["seccomp"], 2)
        self.assertEqual(result["tools"], ["nft", "bpftool"])
        self.assertEqual(result["landlock"], 7)
        self.assertIs(result["binding"], False)

    def test_unavailable_syscall_and_v2(self):
        self.paths["proc/self/cgroup"] = "1:cpu:/\n"
        self.kernel.syscall.return_value = -1
        result = self.observe()
        self.assertIn("landlock", result)
        self.assertIsNone(result["landlock"])
        self.assertIs(result["cgroup_v2"], False)
        self.assertIs(result["binding"], False)

    def test_reject_wrong_guest_before_kernel_query(self):
        for attr in ("machine", "release"):
            with (
                self.subTest(attr=attr),
                patch.object(self.machine, attr, "unknown"),
                self.assertRaises(ValueError),
            ):
                self.observe()
        self.kernel.syscall.assert_not_called()

    def test_reject_untrusted_metadata(self):
        for bad in (["private data", "0000"], ["unknown", "1012"]):
            self.args[:2] = bad
            with self.assertRaises(ValueError):
                self.observe()

    def test_deny_unsealed_root_or_shared_namespaces(self):
        for name in NS:
            with (
                patch.dict(self.links, {f"proc/self/ns/{name}": f"{name}:[1]"}),
                self.assertRaises(ValueError),
            ):
                self.observe()
        with (
            patch.dict(self.links, {"proc/self/fd/1": "socket:[1]"}),
            self.assertRaises(ValueError),
        ):
            self.observe()
        self.entries.append("sys")
        with self.assertRaises(ValueError):
            self.observe()

    def test_reject_privileges_and_incomplete_evidence(self):
        for key in CAPS + ["NoNewPrivs", "Pid", "Seccomp"]:
            for replacement in ("", key + ":\t8"):
                bad = "\n".join(
                    replacement if line.startswith(key + ":") else line
                    for line in STATUS.splitlines()
                )
                with (
                    patch.dict(self.paths, {"proc/self/status": bad}),
                    self.subTest(key=key),
                    self.assertRaises(ValueError),
                ):
                    self.observe()

    def test_only_null_reject_routes_are_idle(self):
        zero = "0" * 32
        sentinel = (
            f"{zero} 00 {zero} 00 {zero} ffffffff 00000001 00000000 00200200 lo\n"
        )
        self.paths["proc/net/route"] = ""
        self.paths["proc/net/ipv6_route"] = sentinel * 2
        self.assertIs(self.observe().get("lo_only_idle"), True)
        for bad in (
            sentinel.replace("00200200", "00000001"),
            sentinel.replace("lo", "eth0"),
            sentinel.replace(zero, "1" * 32),
        ):
            self.paths["proc/net/ipv6_route"] = bad
            with self.assertRaises(ValueError):
                self.observe()

    def test_reject_activity_or_incomplete_tables(self):
        for key in ("dev", "route", "tcp", "tcp6", "ipv6_route"):
            path = "proc/net/" + key
            with (
                patch.dict(self.paths, {path: self.paths[path] + "\nexternal"}),
                self.subTest(key=key),
                self.assertRaises(ValueError),
            ):
                self.observe()
        for bad in ("", LO.replace("0", "9"), "eth0: 0"):
            with (
                patch.dict(self.paths, {"proc/net/dev": "Inter-|\n face |\n" + bad}),
                self.assertRaises(ValueError),
            ):
                self.observe()
        with (
            patch.dict(self.paths, {"proc/net/tcp": ""}),
            self.assertRaises(ValueError),
        ):
            self.observe()
