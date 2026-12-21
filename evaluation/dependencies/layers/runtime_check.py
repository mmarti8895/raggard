"""Run the pinned schema-only OCI candidate in a disposable Linux namespace."""

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import unittest
from pathlib import Path

INDEX = "e4d12307d16166c50e56af5ef3a5c99e5994cc93a5c543c93b22478a82445d61"
RECEIPT = "ab66a117a891d371cbf920befd2c4ac219791105ea981dc07c3d00fcae5ebe3f"
ROOT = Path("/tmp")
CHECKS = """
import ctypes, errno, importlib.util, os, resource, socket, sys
assert sys.version_info[:3] == (3, 12, 10)
assert os.getuid() == os.getgid() == 1000
libc = ctypes.CDLL(None)
header = (ctypes.c_uint32 * 2)(0x20080522, 0)
capabilities = (ctypes.c_uint32 * 6)()
assert libc.capget(header, capabilities) == 0 and not any(capabilities)
assert libc.prctl(39, 0, 0, 0, 0) == 1
assert libc.prctl(21, 0, 0, 0, 0) == 2
assert sys.flags.no_site and sys.flags.ignore_environment
assert not any(map(importlib.util.find_spec, ("pip", "ensurepip", "requests")))
assert os.getcwd() == "/app"
assert not any(map(os.path.exists, ("/mnt/c", "/proc/self", "/run/user/999")))
assert resource.getrlimit(resource.RLIMIT_CORE)[0] == 0
for path in ("/", "/app"):
    assert os.statvfs(path).f_flag & os.ST_RDONLY
    try:
        open(path + "/write-test", "xb")
    except OSError as error:
        assert error.errno == errno.EROFS
    else:
        raise AssertionError("Writable root")
try:
    socket.socket(socket.AF_INET, socket.SOCK_STREAM)
except OSError as error:
    assert error.errno in (errno.EPERM, errno.EAFNOSUPPORT)
else:
    raise AssertionError("IP sockets enabled")
print("offline read-only uid=1000")
"""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Runtime(unittest.TestCase):
    def test_private_schema_job(self):
        self.assertTrue(__debug__)
        self.assertEqual(os.getpid(), 1)
        self.assertEqual(
            Path("/proc/self/uid_map").read_text().split(), ["0", "999", "1"]
        )
        self.assertEqual(
            Path("/proc/self/gid_map").read_text().split(), ["0", "989", "1"]
        )
        interfaces = Path("/proc/net/dev").read_text().splitlines()[2:]
        self.assertEqual([row.split(":")[0].strip() for row in interfaces], ["lo"])
        self.assertIn("NoNewPrivs:\t1", Path("/proc/self/status").read_text())
        self.assertIn("Seccomp:\t2", Path("/proc/self/status").read_text())
        group = (
            Path("/sys/fs/cgroup")
            / Path("/proc/self/cgroup").read_text().strip().split("::/")[1]
        )
        for field, value in {
            "memory.max": "268435456",
            "memory.swap.max": "0",
            "pids.max": "64",
            "cpu.max": "100000 100000",
        }.items():
            self.assertEqual((group / field).read_text().strip(), value)
        self.assertEqual(
            sha(Path("/usr/bin/python3.12").read_bytes()),
            "665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a",
        )
        layout, stage = map(Path, sys.argv[1:])
        with (layout / "index.json").open("rb") as index:
            raw = index.read(65537)
        self.assertEqual(sha(raw), INDEX)
        with (stage / "inventory.json").open("rb") as inventory:
            receipt = inventory.read(65537)
        self.assertEqual(sha(receipt), RECEIPT)
        subprocess.run(
            [
                "/usr/bin/mount",
                "-t",
                "tmpfs",
                "-o",
                "size=166m,nodev,nosuid",
                "tmpfs",
                "/tmp",
            ],
            timeout=5,
            check=True,
        )
        self.assertFalse(list(ROOT.iterdir()))
        self.unpack(layout, json.loads(raw)["manifests"][0])
        (ROOT / "app").mkdir()
        files = json.loads(receipt)["files"]
        for name, digest in files.items():
            if name.startswith("contracts/"):
                content = (stage / name).read_bytes()
                self.assertEqual(sha(content), digest)
                target = ROOT / "app" / name.removeprefix("contracts/")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        compose = (stage / "compose.json").read_bytes()
        self.assertEqual(sha(compose), files["compose.json"])
        command = json.loads(compose)["services"]["contracts"]["command"]
        shutil.copytree(ROOT / "app", ROOT / "drift")
        (ROOT / "drift/docs/contracts/local-query.schema.json").write_bytes(b"{}")
        subprocess.run(
            ["/usr/bin/mount", "-o", "remount,bind,ro,nodev,nosuid", "/tmp"],
            timeout=5,
            check=True,
        )
        self.assertTrue(os.statvfs(ROOT).f_flag & os.ST_RDONLY, "Writable candidate")
        probe = self.run_in_root("/app", ["python", "-E", "-S", "-B", "-c", CHECKS])
        self.assertEqual(probe.returncode, 0, probe.stderr)
        self.assertEqual(probe.stdout, "offline read-only uid=1000\n")
        result = self.run_in_root("/app", command)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
        drift = self.run_in_root("/drift", command)
        self.assertEqual(drift.returncode, 1)
        self.assertEqual(
            drift.stderr, "local-query.schema.json differs from generated schema\n"
        )

    def run_in_root(self, cwd, command):
        return subprocess.run(
            [
                "/usr/bin/unshare",
                "--map-user=1000",
                "--map-group=1000",
                "--root=/tmp",
                f"--wd={cwd}",
                "--",
                *command,
            ],
            env={"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )

    def unpack(self, layout, descriptor):
        def read(item):
            path = layout / "blobs/sha256" / item["digest"].removeprefix("sha256:")
            with path.open("rb") as stream:
                data = stream.read(item["size"] + 1)
            self.assertEqual(len(data), item["size"])
            self.assertEqual("sha256:" + sha(data), item["digest"])
            return data

        manifest = json.loads(read(descriptor))
        config = json.loads(read(manifest["config"]))
        self.assertEqual(config["config"]["User"], "1000:1000")
        links = []
        count = 0
        for layer in manifest["layers"]:
            with tarfile.open(fileobj=io.BytesIO(read(layer)), mode="r|*") as archive:
                for member in archive:
                    count += 1
                    path = ROOT / member.name
                    self.assertTrue(path.is_relative_to(ROOT))
                    self.assertNotIn("..", path.parts)
                    if member.isdir():
                        path.mkdir(exist_ok=True)
                    elif member.isfile():
                        src = archive.extractfile(member)
                        assert src is not None
                        with src, path.open("wb") as dst:
                            shutil.copyfileobj(src, dst)
                        path.chmod(member.mode & 0o777)
                    else:
                        self.assertTrue(member.issym() or member.islnk())
                        links.append((member, path))
        self.assertEqual(count, 6092)
        for member, path in links:
            if member.issym():
                path.symlink_to(member.linkname)
            else:
                self.assertTrue((ROOT / member.linkname).resolve().is_relative_to(ROOT))
                path.hardlink_to(ROOT / member.linkname)


if __name__ == "__main__":
    Runtime("test_private_schema_job").debug()
    print("Schema command and drift rejection passed")
