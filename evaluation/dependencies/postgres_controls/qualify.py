"""Bounded RG-P0-DEPS-PG-05 observations, never dependency acceptance."""

import argparse
import asyncio
import ctypes
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import selectors
import signal
import socket
import stat
import subprocess
import sys
import tarfile
import threading
import time
from types import MappingProxyType
import zipfile


EXPECTED_CASES = {
    "prepared-valid-0": "pass", "prepared-empty-0": "behavior_failure",
    "prepared-empty-None": "pass", "prepared-error-0": "behavior_failure",
    "prepared-error-None": "pass", "pool-cancel-waiting": "pass", "pool-cancel-query": "pass",
    "marker-reset-False-normal": "behavior_failure", "marker-reset-True-normal": "pass",
    "marker-reset-True-error": "pass", "marker-reset-True-cancel": "pass",
    "stalled-unclosed": "behavior_failure", "stalled-managed": "pass",
}

NATIVE_MANIFEST_SHA = "e3e5844e35ff62c74e2ad383d61d6eb77195aa2206cfce0602839923be69abc9"
PGDG_SERVER_SHA = "05a387c8d24d74465ca6f25edc85a5ab2b60e71016d77084438d4de0df8fed5e"
CANDIDATE_LOCK_SHA = "5e9033523951958d93cf0ba7bc02928e953410d054b0f14015f6de2f26e83b7b"


@dataclass(frozen=True)
class Profile:
    name: str
    manifest_sha256: str
    server_version: int
    libpq_version: int
    python_flags: tuple[str, ...]


PROFILES = MappingProxyType({
    "historical16.15": Profile("historical16.15", NATIVE_MANIFEST_SHA, 160015, 160015, ("-I", "-B")),
    "pgdg16-alias": Profile("pgdg16-alias", "6318454b6030614ac5b79cb2644df8ec3b134e5f601e7df3d9f3484159ac6337",
                            160016, 160016, ("-I", "-B", "-S")),
})


@dataclass(frozen=True)
class ProfileInputs:
    profile: str
    native_root: Path
    native_manifest: Path
    wheel_directory: Path | None = None
    python_environment: Path | None = None

    def arguments(self) -> list[str]:
        arguments = ["--profile", self.profile, "--native-root", str(self.native_root),
                     "--native-manifest", str(self.native_manifest)]
        if self.wheel_directory is not None:
            arguments += ["--wheel-directory", str(self.wheel_directory)]
        if self.python_environment is not None:
            arguments += ["--python-environment", str(self.python_environment)]
        return arguments


@dataclass(frozen=True)
class VerifiedProfile:
    inputs: ProfileInputs
    provenance: dict


def native_environment(verified: VerifiedProfile) -> dict[str, str]:
    if not isinstance(verified, VerifiedProfile):
        raise TypeError("Native environment requires VerifiedProfile")
    root = verified.inputs.native_root.resolve(strict=True)
    return {"PATH": f"{root / 'usr/lib/postgresql/16/bin'}:/usr/bin:/bin", "LANG": "C.UTF-8",
            "LD_LIBRARY_PATH": str(root / "usr/lib/x86_64-linux-gnu")}


def python_process_environment(verified: VerifiedProfile) -> dict[str, str]:
    if not isinstance(verified, VerifiedProfile):
        raise TypeError("Python environment requires VerifiedProfile")
    if verified.inputs.profile == "pgdg16-alias":
        return {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    return native_environment(verified)


class QualificationInterrupted(BaseException):
    def __init__(self, signum: int):
        self.signum = signum


def interrupt_qualification(signum, frame):
    raise QualificationInterrupted(signum)


@dataclass(frozen=True)
class PreparedObservation:
    iteration: int
    server_count: int


@dataclass(frozen=True)
class MarkerObservation:
    phase: str
    backend_pid: int
    marker: str | None


@dataclass(frozen=True)
class LifecycleObservation:
    events: tuple[str, ...]
    reused_value: int
    pending_tasks: tuple[str, ...]


def check_prepared_growth(samples: tuple[PreparedObservation, ...], bound: int) -> str:
    if tuple(s.iteration for s in samples) != (0, 10, 20) or any(s.server_count < 0 for s in samples):
        return "setup_failure"
    return "behavior_failure" if any(s.server_count > bound for s in samples) else "pass"


def check_marker_reset(samples: tuple[MarkerObservation, ...]) -> str:
    if len(samples) != 2 or tuple(s.phase for s in samples) != ("set", "reused"):
        return "setup_failure"
    if samples[0].marker != "synthetic-tenant-a" or samples[0].backend_pid != samples[1].backend_pid:
        return "setup_failure"
    return "pass" if samples[-1].marker in (None, "") else "behavior_failure"


def check_pool_lifecycle(observation: LifecycleObservation) -> str:
    if observation.events != ("blocked", "cancelled", "reused", "closed"):
        return "setup_failure"
    return "pass" if observation.reused_value == 42 and not observation.pending_tasks else "behavior_failure"


def check_stalled_connect(events: list[dict], timed_out: bool, exit_code: int) -> str:
    names = [event.get("event") for event in events]
    if names[:2] != ["accepted_startup", "main_error"] or "peer_error" in names:
        return "setup_failure"
    if timed_out and exit_code in (-15, -9):
        workers = [worker for event in events if event.get("event") == "cancellation_snapshot"
                   for worker in event.get("workers", [])]
        if any(worker.get("name", "").startswith("rgpg05-stalled-worker")
               and worker.get("cancelling", 0) > 0 and worker.get("done") is False for worker in workers):
            return "behavior_failure"
        return "setup_failure"
    return "pass" if exit_code == 0 and names[-2:] == ["explicit_close", "error_propagated"] else "setup_failure"


def check_suite(cases: list[dict]) -> str:
    if len(cases) != len(EXPECTED_CASES) or {case["id"] for case in cases} != set(EXPECTED_CASES):
        return "setup_failure"
    if any(case["status"] == "setup_failure" for case in cases):
        return "setup_failure"
    return "expected_observations" if all(case["status"] == EXPECTED_CASES[case["id"]] for case in cases) else "unexpected_observation"


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified_bytes(path: Path, expected: str, limit: int) -> bytes:
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Artifact is not a bounded regular file: {path}")
    raw = path.read_bytes()
    if len(raw) > limit or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Trusted artifact hash mismatch: {path}")
    return raw


def verify_inputs(native_root: Path, native_manifest: Path) -> dict:
    manifest_raw = verified_bytes(native_manifest, NATIVE_MANIFEST_SHA, 2 * 1024 * 1024)
    lock_path = Path(__file__).resolve().parents[3] / "docs/phase0/dependency-results/resolution/candidate.lock"
    lock_raw = verified_bytes(lock_path, CANDIDATE_LOCK_SHA, 1024 * 1024)
    records = json.loads(manifest_raw)["records"]
    members = {}
    for record in records:
        archive = Path(record["archive"])
        raw = verified_bytes(archive, record["sha256"], 32 * 1024 * 1024)
        if len(raw) != record["bytes"]:
            raise ValueError("Native archive size mismatch")
        decoded = subprocess.run(["/usr/bin/dpkg-deb", "--fsys-tarfile", str(archive)],
                                 env={"PATH": "/usr/bin:/bin", "LANG": "C"},
                                 capture_output=True, check=True, timeout=10).stdout
        with tarfile.open(fileobj=io.BytesIO(decoded)) as package:
            for member in package:
                relative = PurePosixPath(member.name)
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError("Unsafe trusted archive member")
                if member.isdir():
                    continue
                path = native_root / relative
                if not path.resolve().is_relative_to(native_root):
                    raise ValueError("Extracted member escapes native root")
                if member.issym():
                    if not path.is_symlink() or os.readlink(path) != member.linkname:
                        raise ValueError(f"Extracted link differs from trusted archive: {relative}")
                    binding = {"member": str(relative), "target": member.linkname}
                elif member.isfile():
                    expected = hashlib.sha256(package.extractfile(member).read()).hexdigest()
                    if path.is_symlink() or path.stat().st_size != member.size:
                        raise ValueError(f"Extracted member type or size mismatch: {relative}")
                    verified_bytes(path, expected, 64 * 1024 * 1024)
                    binding = {"member": str(relative), "sha256": expected}
                else:
                    raise ValueError("Unsupported trusted archive member type")
                if str(relative) in members and members[str(relative)] != binding:
                    raise ValueError("Conflicting trusted archive members")
                members[str(relative)] = binding
    linker = "usr/lib/x86_64-linux-gnu/libpq.so"
    if not (native_root / linker).is_symlink() or os.readlink(native_root / linker) != "libpq.so.5":
        raise ValueError("Unexpected libpq linker-name alias")
    installed = {str(path.relative_to(native_root)) for path in native_root.rglob("*") if not stat.S_ISDIR(path.lstat().st_mode)}
    if installed != set(members) | {linker}:
        raise ValueError("Unbound files in the native loader/executable root")
    native_bindings = sorted(members.values(), key=lambda item: item["member"])
    result = {"native_artifacts": records, "native_manifest_sha256": NATIVE_MANIFEST_SHA,
              "candidate_lock_sha256": CANDIDATE_LOCK_SHA, "native_member_count": len(members),
              "native_binding_sha256": hashlib.sha256(json.dumps(native_bindings, sort_keys=True).encode()).hexdigest(),
              "archive_reader": {"path": "/usr/bin/dpkg-deb", "sha256": digest(Path("/usr/bin/dpkg-deb"))},
              "python_packages": []}
    for distribution, version, wheel, package_name in [
        ("psycopg", "3.3.9", "psycopg-3.3.9-py3-none-any.whl", "psycopg"),
        ("psycopg-pool", "3.3.3", "psycopg_pool-3.3.3-py3-none-any.whl", "psycopg_pool"),
    ]:
        entry = next(line for line in lock_raw.decode().replace("\\\n", " ").splitlines()
                     if line.startswith(f"{distribution}=={version} "))
        allowed = re.findall(r"--hash=sha256:([0-9a-f]{64})", entry)
        wheel_path = native_root.parent / "artifacts/wheels" / wheel
        wheel_hash = digest(wheel_path)
        if wheel_hash not in allowed:
            raise ValueError(f"Wheel is outside the trusted lock: {wheel}")
        wheel_raw = verified_bytes(wheel_path, wheel_hash, 2 * 1024 * 1024)
        package = importlib.metadata.distribution(distribution)
        package_paths = set()
        with zipfile.ZipFile(io.BytesIO(wheel_raw)) as archive:
            for member in archive.infolist():
                relative = PurePosixPath(member.filename)
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError("Unsafe trusted wheel member")
                if member.is_dir():
                    continue
                if member.filename.startswith(package_name + "/") or member.filename.endswith((".dist-info/METADATA", ".dist-info/WHEEL")):
                    path = Path(package.locate_file(member.filename))
                    if not stat.S_ISREG(path.lstat().st_mode) or path.read_bytes() != archive.read(member):
                        raise ValueError(f"Installed Python member differs from trusted wheel: {member.filename}")
                    if member.filename.startswith(package_name + "/"):
                        package_paths.add(path.resolve())
        package_root = Path(package.locate_file(package_name)).resolve()
        actual_paths = {path.resolve() for path in package_root.rglob("*") if not stat.S_ISDIR(path.lstat().st_mode)}
        if actual_paths != package_paths:
            raise ValueError(f"Unbound installed Python code or bytecode: {distribution}")
        result["python_packages"].append({"name": distribution, "version": version,
                                           "wheel": str(wheel_path), "wheel_sha256": wheel_hash,
                                           "verified_package_files": len(package_paths)})
    return result


class _ArtifactReader:
    def __init__(self):
        self._ancestors: set[Path] = set()

    def member(self, root: Path, name: str) -> Path:
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise ValueError("Unsafe artifact member")
        path = root / relative
        for ancestor in (root, *path.parents):
            if ancestor in self._ancestors:
                continue
            mode = ancestor.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise ValueError(f"Symlink ancestor is forbidden: {ancestor}")
            if not stat.S_ISDIR(mode):
                raise ValueError(f"Artifact ancestor must be a directory: {ancestor}")
            self._ancestors.add(ancestor)
        return path

    def read(self, path: Path, expected: str, limit: int, mode: int | None = None) -> bytes:
        self.member(path.parent, path.name)
        observed = path.lstat()
        if not stat.S_ISREG(observed.st_mode) or observed.st_mode & 0o6000:
            raise ValueError(f"Artifact is not a safe regular file: {path}")
        if mode is not None and stat.S_IMODE(observed.st_mode) != mode:
            raise ValueError(f"Artifact mode mismatch: {path}")
        return verified_bytes(path, expected, limit)


def checked_member(root: Path, name: str) -> Path:
    return _ArtifactReader().member(root, name)


def strict_bytes(path: Path, expected: str, limit: int, mode: int | None = None) -> bytes:
    return _ArtifactReader().read(path, expected, limit, mode)


def tree_members(root: Path) -> set[str]:
    checked_member(root.parent, root.name)
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError("Artifact root must be a directory")
    result = set()
    for path in root.rglob("*"):
        mode = path.lstat().st_mode
        if mode & 0o6000:
            raise ValueError(f"Set-id artifact member: {path}")
        if not stat.S_ISDIR(mode):
            result.add(path.relative_to(root).as_posix())
    return result


def candidate_manifest(path: Path) -> dict:
    raw = strict_bytes(path, PROFILES["pgdg16-alias"].manifest_sha256, 128 * 1024)
    manifest = json.loads(raw)
    repository = Path(__file__).resolve().parents[3]
    base_reference = manifest["base_preparation"]
    base = json.loads(strict_bytes(repository / base_reference["path"], base_reference["sha256"], 128 * 1024))
    if (manifest["profile"] != "pgdg16-alias" or manifest["packages"] != base["packages"]
            or manifest["installed_base_files"] != base["installation"]["files"]
            or manifest["server_version_num"] != 160016 or manifest["libpq_version_num"] != 160016
            or manifest["expected_non_directory_members"] != 1945
            or manifest["extra_members"] != [{"path": "usr/lib/x86_64-linux-gnu/libpq.so", "symlink": "libpq.so.5"}]):
        raise ValueError("Unsupported candidate profile contract")
    return manifest


def candidate_snapshot(manifest: dict) -> dict:
    repository = Path(__file__).resolve().parents[3]
    reference = manifest["python"]["environment_snapshot"]
    snapshot = json.loads(strict_bytes(repository / reference["path"], reference["sha256"], 128 * 1024))
    strict_bytes(Path(snapshot["interpreter_path"]), snapshot["interpreter_sha256"], 32 * 1024 * 1024, 0o755)
    return snapshot


def profile_command(inputs: ProfileInputs, executable: Path | None = None) -> list[str]:
    profile = PROFILES[inputs.profile]
    selected = str(executable) if executable is not None else sys.executable
    if inputs.profile == "pgdg16-alias":
        manifest = candidate_manifest(inputs.native_manifest)
        python = manifest["python"]
        environment = Path(python["executable"]).parent.parent
        repository = Path(__file__).resolve().parents[3]
        if (inputs.native_root != repository / manifest["native_root"]
                or inputs.wheel_directory != Path(python["wheel_directory"])
                or inputs.python_environment != environment):
            raise ValueError("Candidate native, wheel or environment path is not the exact bound lexical path")
        snapshot = candidate_snapshot(manifest)
        selected = snapshot["interpreter_path"]
        if (not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode
                or sys.executable != selected or list(sys.version_info[:2]) != python["major_minor"]
                or executable is not None and str(executable) != selected):
            raise ValueError("Candidate startup requires the trusted host interpreter with -I -B -S")
    return [selected, *profile.python_flags, str(Path(__file__).resolve()), *inputs.arguments()]


def verify_candidate_artifacts(native_root: Path, wheels: Path, environment: Path, native_manifest: Path) -> dict:
    """Authenticate bytes without importing packages; roots may be isolated fixture copies."""
    reader = _ArtifactReader()
    manifest = candidate_manifest(native_manifest)
    repository = Path(__file__).resolve().parents[3]
    inventory_reference = manifest["installed_base_files"]
    inventory = json.loads(reader.read(repository / inventory_reference["path"], inventory_reference["sha256"], 1024 * 1024))
    expected_inventory = {item["path"]: item for item in inventory}
    members, directories = {}, {}
    for record in manifest["packages"]:
        archive = Path(record["archive_path"])
        raw = reader.read(archive, record["sha256"], 32 * 1024 * 1024)
        if len(raw) != record["bytes"]:
            raise ValueError("Native archive size mismatch")
        decoded = subprocess.run(["/usr/bin/dpkg-deb", "--fsys-tarfile", str(archive)],
                                 env={"PATH": "/usr/bin:/bin", "LANG": "C"},
                                 capture_output=True, check=True, timeout=10).stdout
        with tarfile.open(fileobj=io.BytesIO(decoded)) as package:
            for member in package:
                relative = PurePosixPath(member.name)
                if member.name in (".", "./") and member.isdir():
                    continue
                path = reader.member(native_root, member.name)
                key = relative.as_posix()
                if member.mode & 0o6000:
                    raise ValueError("Set-id archive member")
                if member.isdir():
                    if not stat.S_ISDIR(path.lstat().st_mode) or stat.S_IMODE(path.lstat().st_mode) != member.mode:
                        raise ValueError(f"Native directory type or mode mismatch: {key}")
                    directories[key] = member.mode
                    continue
                if member.issym():
                    if (not path.is_symlink() or os.readlink(path) != member.linkname
                            or stat.S_IMODE(path.lstat().st_mode) != member.mode
                            or not path.resolve().is_relative_to(native_root.resolve())):
                        raise ValueError(f"Native symlink mismatch or escape: {key}")
                    binding = {"path": key, "symlink": member.linkname}
                elif member.isfile():
                    expected = hashlib.sha256(package.extractfile(member).read()).hexdigest()
                    installed = reader.read(path, expected, 64 * 1024 * 1024, member.mode)
                    if len(installed) != member.size:
                        raise ValueError(f"Native file size mismatch: {key}")
                    binding = {"path": key, "sha256": expected}
                else:
                    raise ValueError("Unsupported native archive member type")
                if key in members and members[key] != binding:
                    raise ValueError("Conflicting native archive members")
                members[key] = binding
    if len(members) != 1944 or members != expected_inventory:
        raise ValueError("Native archives differ from pinned base inventory")
    alias_name = "usr/lib/x86_64-linux-gnu/libpq.so"
    alias = reader.member(native_root, alias_name)
    if not alias.is_symlink() or os.readlink(alias) != "libpq.so.5" or stat.S_IMODE(alias.lstat().st_mode) != 0o777:
        raise ValueError("Unexpected libpq linker-name alias")
    if alias.resolve(strict=True) != native_root / manifest["libpq_relative_path"]:
        raise ValueError("Alias does not resolve to the candidate libpq")
    if tree_members(native_root) != set(members) | {alias_name}:
        raise ValueError("Unbound native members")
    actual_directories = {p.relative_to(native_root).as_posix() for p in native_root.rglob("*") if stat.S_ISDIR(p.lstat().st_mode)}
    if actual_directories != set(directories):
        raise ValueError("Unbound native directories")

    python = manifest["python"]
    lock_reference = python["candidate_lock"]
    if lock_reference["sha256"] != CANDIDATE_LOCK_SHA:
        raise ValueError("Candidate lock identity mismatch")
    lock = reader.read(repository / lock_reference["path"], CANDIDATE_LOCK_SHA, 1024 * 1024).decode().replace("\\\n", " ")
    snapshot_reference = python["environment_snapshot"]
    snapshot = candidate_snapshot(manifest)
    for member in tree_members(environment):
        name = PurePosixPath(member).name
        if name.endswith("._pth") or name.startswith(("sitecustomize.", "usercustomize.")):
            raise ValueError(f"Environment startup override is forbidden: {member}")
    site_relative = Path(python["site_packages"]).relative_to(snapshot["environment"])
    site = reader.member(environment, site_relative.as_posix())
    expected_site = set()
    for record in snapshot["files"]:
        path = reader.member(environment, record["path"])
        raw = reader.read(path, record["sha256"], 2 * 1024 * 1024, 0o664)
        if len(raw) != record["bytes"]:
            raise ValueError("Installed Python file size mismatch")
        expected_site.add(path.relative_to(site).as_posix())
    if len(expected_site) != 127 or tree_members(site) != expected_site:
        raise ValueError("Unbound installed Python files")
    expected_site_directories = {str(parent) for name in expected_site for parent in PurePosixPath(name).parents if str(parent) != "."}
    actual_site_directories = {p.relative_to(site).as_posix() for p in site.rglob("*") if stat.S_ISDIR(p.lstat().st_mode)}
    if actual_site_directories != expected_site_directories:
        raise ValueError("Unbound installed Python directories")
    config = snapshot["pyvenv_config"].encode()
    reader.read(environment / "pyvenv.cfg", hashlib.sha256(config).hexdigest(), 4096, 0o664)
    executable = reader.member(environment, "bin/python")
    if not executable.is_symlink() or os.readlink(executable) != "/usr/bin/python3":
        raise ValueError("Unexpected environment interpreter link")
    if executable.resolve(strict=True) != Path(snapshot["interpreter_path"]):
        raise ValueError("Unexpected environment interpreter target")
    expected_wheels = {record["filename"] for record in python["packages"]}
    if tree_members(wheels) != expected_wheels:
        raise ValueError("Unbound wheel directory members")
    python_packages = []
    for record in python["packages"]:
        entries = [line for line in lock.splitlines() if line.startswith(f"{record['name']}=={record['version']} ")]
        if len(entries) != 1 or record["sha256"] not in re.findall(r"--hash=sha256:([0-9a-f]{64})", entries[0]):
            raise ValueError("Wheel is outside the trusted lock")
        wheel = reader.member(wheels, record["filename"])
        raw = reader.read(wheel, record["sha256"], 2 * 1024 * 1024, 0o664)
        if len(raw) != record["bytes"]:
            raise ValueError("Wheel size mismatch")
        matched = set()
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            for member in archive.infolist():
                path = reader.member(site, member.filename)
                if member.is_dir():
                    continue
                if member.filename.endswith(".dist-info/RECORD"):
                    continue
                if member.filename not in expected_site or path.read_bytes() != archive.read(member):
                    raise ValueError(f"Installed Python member differs from wheel: {member.filename}")
                matched.add(member.filename)
        if not matched:
            raise ValueError("Empty candidate wheel")
        python_packages.append({"name": record["name"], "version": record["version"], "wheel_sha256": record["sha256"],
                                "verified_wheel_members": len(matched)})
    return {"profile": "pgdg16-alias", "native_manifest_sha256": PROFILES["pgdg16-alias"].manifest_sha256,
            "base_manifest_sha256": manifest["base_preparation"]["sha256"], "candidate_lock_sha256": CANDIDATE_LOCK_SHA,
            "environment_snapshot_sha256": snapshot_reference["sha256"], "native_member_count": 1945,
            "native_artifacts": manifest["packages"], "python_file_count": len(expected_site), "python_packages": python_packages,
            "archive_reader": {"path": "/usr/bin/dpkg-deb", "sha256": digest(Path("/usr/bin/dpkg-deb"))}}


def verify_profile(inputs: ProfileInputs) -> VerifiedProfile:
    if inputs.profile not in PROFILES:
        raise ValueError("Unknown explicit profile")
    if inputs.profile == "historical16.15":
        if inputs.wheel_directory is not None or inputs.python_environment is not None:
            raise ValueError("Historical profile does not accept candidate environment inputs")
        return VerifiedProfile(inputs, verify_inputs(inputs.native_root, inputs.native_manifest))
    profile_command(inputs)
    if any(name in sys.modules for name in ("psycopg", "psycopg_pool", "typing_extensions", "_virtualenv", "sitecustomize", "usercustomize")):
        raise ValueError("Candidate dependency or site hooks loaded before provenance")
    controls = [name for name in os.environ if name.startswith(("LD_", "DYLD_"))
                or name in ("GLIBC_TUNABLES", "GCONV_PATH", "LOCPATH", "LIBPATH", "SHLIB_PATH")]
    if controls:
        raise ValueError(f"Candidate startup requires a clean native loader environment: {sorted(controls)}")
    provenance = verify_candidate_artifacts(inputs.native_root, inputs.wheel_directory, inputs.python_environment, inputs.native_manifest)
    return VerifiedProfile(inputs, provenance)


def activate_profile(verified: VerifiedProfile) -> ctypes.CDLL | None:
    if not isinstance(verified, VerifiedProfile):
        raise TypeError("Activation requires VerifiedProfile")
    inputs = verified.inputs
    os.environ["PSYCOPG_IMPL"] = "python"
    if inputs.profile == "pgdg16-alias":
        library = inputs.native_root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16"
        handle = ctypes.CDLL(str(library))
        sys.path.append(str(inputs.python_environment / "lib/python3.12/site-packages"))
        previous = os.environ.get("LD_LIBRARY_PATH")
        try:
            os.environ["LD_LIBRARY_PATH"] = str(library.parent)
            import psycopg
        finally:
            if previous is None:
                os.environ.pop("LD_LIBRARY_PATH", None)
            else:
                os.environ["LD_LIBRARY_PATH"] = previous
        return handle
    return None


def check_client_identity(profile: Profile, packages: dict, version: int, implementation: str,
                          loaded_paths: list[str], expected_library: Path) -> None:
    if (packages != {"psycopg": "3.3.9", "psycopg-pool": "3.3.3"}
            or version != profile.libpq_version or implementation != "python"):
        raise ValueError("Wrong driver, pool or libpq implementation")
    if loaded_paths != [str(expected_library)]:
        raise ValueError("The process did not load the retained libpq")


def check_server_identity(profile: Profile, identity: tuple) -> None:
    if identity != (str(profile.server_version), None, "raggard_eval"):
        raise ValueError("Wrong server identity or TCP connection")


def process(command: list[str], env: dict, directory: Path, name: str, timeout: float) -> dict:
    if name in ("init", "start"):
        # Both prlimit-wrapped tools launch their sibling postgres, including during initdb.
        tool = Path(command[command.index("--") + 1])
        verified_bytes(tool.with_name("postgres"), PGDG_SERVER_SHA, 64 * 1024 * 1024)
    stdout, stderr = directory / (name + ".stdout"), directory / (name + ".stderr")
    started = time.monotonic()
    with stdout.open("xb") as out, stderr.open("xb") as err:
        child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        timed_out, output_limited = False, False
        selector = selectors.DefaultSelector()
        selector.register(child.stdout, selectors.EVENT_READ, out)
        selector.register(child.stderr, selectors.EVENT_READ, err)
        sizes = {out: 0, err: 0}
        try:
            while selector.get_map():
                if time.monotonic() - started > timeout:
                    timed_out = True
                    break
                for key, _ in selector.select(timeout=0.05):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    remaining = 65536 - sizes[key.data]
                    key.data.write(chunk[:remaining])
                    sizes[key.data] += min(len(chunk), remaining)
                    if len(chunk) > remaining:
                        output_limited = True
                        break
                if output_limited:
                    break
            if timed_out or output_limited:
                os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait(timeout=2)
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait(timeout=2)
            selector.close()
            child.stdout.close()
            child.stderr.close()
    record = {"argv": command, "environment": env, "exit_code": child.returncode,
              "timed_out": timed_out, "output_limited": output_limited, "seconds": round(time.monotonic() - started, 3),
              "stdout": stdout.name, "stderr": stderr.name,
              "stdout_sha256": digest(stdout), "stderr_sha256": digest(stderr)}
    write_json(directory / (name + ".json"), record)
    return record


def prepared_cases(dsn: str):
    import psycopg

    for kind, threshold, bound, expected in [
        ("valid", 0, 1, "pass"),
        ("empty", 0, 0, "behavior_failure"),
        ("empty", None, 0, "pass"),
        ("error", 0, 0, "behavior_failure"),
        ("error", None, 0, "pass"),
    ]:
        samples, catalogs, errors, values = [], [], 0, []
        with psycopg.connect(dsn, autocommit=True, prepare_threshold=threshold) as conn:
            for iteration in range(21):
                if iteration:
                    try:
                        if kind == "valid":
                            values.append(conn.execute("SELECT %s::int", (42,)).fetchone()[0])
                        else:
                            conn.execute(";" if kind == "empty" else "SELECT 1 / 0")
                    except psycopg.errors.DivisionByZero:
                        if kind != "error":
                            raise
                        errors += 1
                    if conn.execute("SELECT 42", prepare=False).fetchone() != (42,):
                        raise RuntimeError("Prepared case could not recover its connection")
                if iteration in (0, 10, 20):
                    rows = conn.execute("SELECT name, statement FROM pg_prepared_statements ORDER BY name", prepare=False).fetchall()
                    samples.append(PreparedObservation(iteration, len(rows)))
                    catalogs.append({"iteration": iteration, "server_statements": rows})
            status = check_prepared_growth(tuple(samples), bound)
            if kind == "valid" and (values != [42] * 20 or samples[-1].server_count != 1):
                status = "setup_failure"
            if errors != (20 if kind == "error" else 0):
                status = "setup_failure"
            yield {"id": f"prepared-{kind}-{threshold}", "expected": expected,
                            "status": status, "bound": bound, "errors": errors,
                            "samples": [asdict(s) for s in samples], "catalogs": catalogs}


async def wait_until(predicate, message: str) -> None:
    try:
        async with asyncio.timeout(3):
            while not await predicate():
                await asyncio.sleep(0.01)
    except TimeoutError as exc:
        raise TimeoutError(message) from exc


async def wait_for_query(observer, pid: int) -> None:
    async def active():
        cursor = await observer.execute("SELECT wait_event FROM pg_stat_activity WHERE pid = %s", (pid,), prepare=False)
        return await cursor.fetchone() == ("PgSleep",)
    await wait_until(active, "Query did not reach PgSleep")


async def cancel_and_observe(task: asyncio.Task) -> None:
    task.cancel()
    try:
        await asyncio.wait_for(task, 3)
    except asyncio.CancelledError:
        return
    raise RuntimeError("Task did not propagate cancellation")


async def pool_cases(dsn: str):
    import psycopg
    from psycopg_pool import AsyncConnectionPool

    async with await psycopg.AsyncConnection.connect(dsn, autocommit=True) as observer:
        for kind in ("waiting", "query"):
            baseline = asyncio.all_tasks()
            events = []
            pool = AsyncConnectionPool(dsn, open=False, min_size=1, max_size=1,
                                       num_workers=1, timeout=3, reconnect_timeout=3,
                                       kwargs={"autocommit": True}, name=f"rgpg05-{kind}")
            await pool.open(wait=True, timeout=3)
            try:
                async with pool.connection() as conn:
                    pid = conn.info.backend_pid
                    if kind == "waiting":
                        async def borrower():
                            async with pool.connection() as second:
                                await second.execute("SELECT 1")
                        task = asyncio.create_task(borrower())
                        async def queued():
                            return pool.get_stats().get("requests_waiting", 0) == 1
                        await wait_until(queued, "Checkout did not enter pool queue")
                    else:
                        task = asyncio.create_task(conn.execute("SELECT pg_sleep(20)"))
                        await wait_for_query(observer, pid)
                    events.append("blocked")
                    await cancel_and_observe(task)
                    events.append("cancelled")
                async with pool.connection() as reused:
                    cursor = await reused.execute("SELECT 42", prepare=False)
                    value = (await cursor.fetchone())[0]
                    reused_pid = reused.info.backend_pid
                    events.append("reused")
            finally:
                await pool.close(timeout=3)
            events.append("closed")
            await asyncio.sleep(0)
            pending = tuple(sorted(t.get_name() for t in asyncio.all_tasks() - baseline if not t.done()))
            observation = LifecycleObservation(tuple(events), value, pending)
            status = check_pool_lifecycle(observation)
            if pid != reused_pid:
                status = "setup_failure"
            yield {"id": f"pool-cancel-{kind}", "expected": "pass", "status": status,
                            "observation": asdict(observation), "backend_pid": pid,
                            "reused_pid": reused_pid, "stats": pool.get_stats()}

        for enabled, finish in ((False, "normal"), (True, "normal"), (True, "error"), (True, "cancel")):
            async def reset(conn):
                await conn.execute("RESET raggard_eval.tenant", prepare=False)
            samples = []
            pool = AsyncConnectionPool(dsn, open=False, min_size=1, max_size=1,
                                       num_workers=1, timeout=3, reconnect_timeout=3,
                                       kwargs={"autocommit": True}, reset=reset if enabled else None,
                                       name=f"rgpg05-marker-{enabled}-{finish}")
            await pool.open(wait=True, timeout=3)
            try:
                async with pool.connection() as conn:
                    cursor = await conn.execute("SELECT set_config('raggard_eval.tenant', %s, false)", ("synthetic-tenant-a",), prepare=False)
                    samples.append(MarkerObservation("set", conn.info.backend_pid, (await cursor.fetchone())[0]))
                    if finish == "error":
                        try:
                            async with conn.transaction():
                                await conn.execute("SELECT 1 / 0", prepare=False)
                        except psycopg.errors.DivisionByZero:
                            pass
                        else:
                            raise RuntimeError("Error control did not raise DivisionByZero")
                    elif finish == "cancel":
                        task = asyncio.create_task(conn.execute("SELECT pg_sleep(20)"))
                        await wait_for_query(observer, conn.info.backend_pid)
                        await cancel_and_observe(task)
                async with pool.connection() as reused:
                    cursor = await reused.execute("SELECT current_setting('raggard_eval.tenant', true)", prepare=False)
                    samples.append(MarkerObservation("reused", reused.info.backend_pid, (await cursor.fetchone())[0]))
                    cursor = await reused.execute("SELECT set_config('raggard_eval.tenant', %s, false)", ("synthetic-tenant-b",), prepare=False)
                    if await cursor.fetchone() != ("synthetic-tenant-b",):
                        raise RuntimeError("Authorized marker positive control failed")
            finally:
                await pool.close(timeout=3)
            yield {"id": f"marker-reset-{enabled}-{finish}",
                            "expected": "pass" if enabled else "behavior_failure",
                            "status": check_marker_reset(tuple(samples)),
                            "samples": [asdict(s) for s in samples]}


def stalled_child(socket_directory: Path, managed: bool, inputs: ProfileInputs) -> int:
    verified = verify_profile(inputs)
    socket_directory = socket_directory.resolve()
    if not socket_directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Silent peer must use the owned synthetic pg-lab root")
    libpq_handle = activate_profile(verified)
    import psycopg
    from psycopg_pool import AsyncConnectionPool

    loaded = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})
    check_client_identity(PROFILES[inputs.profile],
                          {name: importlib.metadata.version(name) for name in ("psycopg", "psycopg-pool")},
                          psycopg.pq.version(), psycopg.pq.__impl__, loaded,
                          inputs.native_root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16")
    socket_directory.mkdir(mode=0o700)
    listener = socket.socket(socket.AF_UNIX)
    listener.bind(str(socket_directory / ".s.PGSQL.55434"))
    listener.listen(1)
    listener.settimeout(3)
    connected, stopped = threading.Event(), threading.Event()

    def emit(event: str, **extra):
        print(json.dumps({"event": event, **extra}), flush=True)

    def peer():
        try:
            conn, _ = listener.accept()
            with conn:
                conn.settimeout(3)
                packet = conn.recv(8, socket.MSG_WAITALL)
                if len(packet) != 8:
                    raise RuntimeError("Incomplete startup packet")
                emit("accepted_startup", first_eight_bytes=packet.hex())
                connected.set()
                stopped.wait(12)
        except Exception as exc:
            emit("peer_error", exception=type(exc).__name__, message=str(exc))

    thread = threading.Thread(target=peer, daemon=True)
    thread.start()

    async def main():
        pool = AsyncConnectionPool(f"host={socket_directory} port=55434 dbname=synthetic user=synthetic connect_timeout=10 password=raggard-synthetic-only",
                                   open=False, min_size=1, max_size=1, num_workers=1,
                                   reconnect_timeout=1, name="rgpg05-stalled")
        await pool.open()
        async def accepted():
            return connected.is_set()
        await wait_until(accepted, "Silent peer did not accept startup")
        emit("main_error")

        def snapshot():
            emit("cancellation_snapshot", workers=[
                {"name": task.get_name(), "cancelling": task.cancelling(), "done": task.done()}
                for task in asyncio.all_tasks() if task.get_name().startswith("rgpg05-stalled")
            ])
        asyncio.get_running_loop().call_later(0.2, snapshot)
        try:
            raise RuntimeError("synthetic startup failure")
        finally:
            if managed:
                await pool.close(timeout=0.5)
                emit("explicit_close")
    try:
        asyncio.run(main())
    except RuntimeError as exc:
        if str(exc) != "synthetic startup failure":
            raise
        emit("error_propagated")
        return 0
    finally:
        stopped.set()
        listener.close()
        thread.join(timeout=1)
    return 2


def qualify(args) -> int:
    inputs = ProfileInputs(args.profile, args.native_root, args.native_manifest,
                           getattr(args, "wheel_directory", None), getattr(args, "python_environment", None))
    profile = PROFILES[inputs.profile]
    verified = verify_profile(inputs) if inputs.profile == "pgdg16-alias" else None
    directory = args.evidence_dir.resolve()
    if not directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Evidence must use the owned synthetic pg-lab root")
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    root = args.native_root.resolve(strict=True)
    binary = root / "usr/lib/postgresql/16/bin"
    library = root / "usr/lib/x86_64-linux-gnu"
    report = {"task_id": "RG-P0-DEPS-PG-05", "requirement_refs": ["CORE-009", "CORE-011", "CORE-012", "HUB-024"],
              "profile": profile.name,
              "started_utc": datetime.now(timezone.utc).isoformat(), "argv": sys.argv,
              "script_sha256": digest(Path(__file__)), "cases": [], "commands": [],
              "dependency_acceptance": "withheld", "status": "setup_failure",
              "limitations": ["Synthetic session markers are not RLS or authorization.",
                              "No namespace, pgvector, checkpoint durability or performance acceptance.",
                              "Resource limits are evaluation bounds, not OS isolation proof."]}
    data = directory / "data"
    sockets = directory / "socket"
    sockets.mkdir(mode=0o700)
    pg_ctl = [str(binary / "pg_ctl"), "-D", str(data)]
    started = False
    previous_handlers = {signum: signal.signal(signum, interrupt_qualification) for signum in (signal.SIGTERM, signal.SIGINT)}
    try:
        if verified is None:
            verified = verify_profile(inputs)
        report["provenance"] = verified.provenance
        env = native_environment(verified)
        write_json(directory / "evidence.json", report)
        libpq_handle = activate_profile(verified)
        import psycopg
        from psycopg.conninfo import make_conninfo
        versions = {name: importlib.metadata.version(name) for name in ("psycopg", "psycopg-pool")}
        report["identity"] = {"packages": versions, "libpq": psycopg.pq.version(), "implementation": psycopg.pq.__impl__,
                              "python": sys.version, "python_executable": sys.executable,
                              "postgres_sha256": digest(binary / "postgres"), "libpq_sha256": digest(library / "libpq.so.5.16")}
        report["identity"]["loaded_libpq"] = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})
        check_client_identity(profile, versions, psycopg.pq.version(), psycopg.pq.__impl__,
                              report["identity"]["loaded_libpq"], library / "libpq.so.5.16")
        thread_counts = subprocess.run(["ps", "-u", str(os.getuid()), "-L", "--no-headers"], capture_output=True, check=True).stdout.splitlines()
        nproc = len(thread_counts) + 64
        limits = ["prlimit", "--as=1073741824", "--cpu=60", "--nofile=256", f"--nproc={nproc}", "--fsize=268435456", "--"]
        report["bounds"] = {"address_space_bytes": 1073741824, "cpu_seconds": 60, "open_files": 256,
                            "user_threads_observed": len(thread_counts), "nproc": nproc,
                            "file_bytes": 268435456, "command_output_bytes_per_stream": 65536, "max_connections": 8,
                            "statement_timeout_ms": 5000, "lock_timeout_ms": 2000,
                            "live_cases_seconds": 45,
                            "stalled_child_seconds": {"stalled-unclosed": 3,
                                                      "stalled-managed": 5 if inputs.profile == "pgdg16-alias" else 3}}
        init = process(limits + [str(binary / "initdb"), "-D", str(data), "-L", str(root / "usr/share/postgresql/16"),
                                "--no-locale", "--encoding=UTF8", "--auth-local=trust", "--auth-host=reject",
                                "--username=raggard_eval", "--data-checksums", "--no-clean"], env, directory, "init", 15)
        report["commands"].append(init)
        if init["exit_code"] or init["timed_out"] or init["output_limited"]:
            raise RuntimeError("initdb failed")
        options = f"-c listen_addresses='' -c unix_socket_directories={sockets} -c unix_socket_permissions=0700 -c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 -c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 -c timezone=UTC -p 55433"
        start = process(limits + pg_ctl + ["-l", str(directory / "postgres.log"), "-o", options, "-w", "-t", "10", "start"], env, directory, "start", 15)
        report["commands"].append(start)
        started = (data / "postmaster.pid").exists()
        if start["exit_code"] or start["timed_out"] or start["output_limited"] or not started:
            raise RuntimeError("Private PostgreSQL startup failed")
        report["owned_postgres_pid"] = int((data / "postmaster.pid").read_text().splitlines()[0])
        dsn = make_conninfo(host=str(sockets), port=55433, dbname="postgres", user="raggard_eval", connect_timeout=3,
                           application_name="raggard_pg05_synthetic", password="raggard-synthetic-only")
        with psycopg.connect(dsn, autocommit=True) as conn:
            identity = conn.execute("SELECT current_setting('server_version_num'), inet_server_addr(), current_user").fetchone()
            check_server_identity(profile, identity)
            report["identity"]["server"] = identity
        for case in prepared_cases(dsn):
            report["cases"].append(case)
            write_json(directory / "evidence.json", report)
        async def collect_pools():
            async for case in pool_cases(dsn):
                report["cases"].append(case)
                write_json(directory / "evidence.json", report)
        asyncio.run(asyncio.wait_for(collect_pools(), timeout=45))
        for managed in (False, True):
            name = "stalled-managed" if managed else "stalled-unclosed"
            stalled_timeout = report["bounds"]["stalled_child_seconds"][name]
            record = process(limits + profile_command(inputs) + ["--stalled-child", str(directory / name),
                                       *( ["--managed"] if managed else [])], python_process_environment(verified), directory, name, stalled_timeout)
            record["timeout_seconds"] = stalled_timeout
            write_json(directory / (name + ".json"), record)
            report["commands"].append(record)
            events = [json.loads(line) for line in (directory / record["stdout"]).read_text().splitlines()]
            status = check_stalled_connect(events, record["timed_out"], record["exit_code"])
            if record["output_limited"] or (managed and record["timed_out"] and status == "pass"):
                status = "setup_failure"
            report["cases"].append({"id": name, "expected": "pass" if managed else "behavior_failure", "status": status,
                                    "events": events, "process": record})
            write_json(directory / "evidence.json", report)
        report["status"] = check_suite(report["cases"])
    except QualificationInterrupted as exc:
        report["status"] = "interrupted"
        report["interruption_signal"] = exc.signum
    except Exception as exc:
        report["error"] = {"type": type(exc).__name__, "message": str(exc)}
    finally:
        for signum in previous_handlers:
            signal.signal(signum, signal.SIG_IGN)
        try:
            if started or (data / "postmaster.pid").exists():
                lines = (data / "postmaster.pid").read_text().splitlines()
                if lines[1] != str(data) or int(lines[0]) != report.get("owned_postgres_pid", int(lines[0])):
                    raise RuntimeError("Refusing shutdown of an unowned PostgreSQL process")
                report["owned_postgres_pid"] = int(lines[0])
                stop = process(pg_ctl + ["-m", "fast", "-w", "-t", "10", "stop"], env, directory, "stop", 15)
                report["commands"].append(stop)
                if stop["exit_code"] or stop["timed_out"] or stop["output_limited"]:
                    report["status"] = "setup_failure"
        except Exception as exc:
            report["cleanup_error"] = {"type": type(exc).__name__, "message": str(exc)}
            report["status"] = "setup_failure"
        finally:
            report["shutdown"] = {"pidfile_absent": not (data / "postmaster.pid").exists(),
                                  "postgres_socket_absent": not (sockets / ".s.PGSQL.55433").exists(),
                                  "owned_process_absent": not Path("/proc", str(report.get("owned_postgres_pid", 0))).exists()}
            if not all(report["shutdown"].values()):
                report["status"] = "setup_failure"
            write_json(directory / "evidence.json", report)
            for signum, handler in previous_handlers.items():
                signal.signal(signum, handler)
    print(json.dumps({"status": report["status"], "evidence": str(directory / "evidence.json"), "cases": len(report["cases"])}))
    if report["status"] == "interrupted":
        return 128 + report["interruption_signal"]
    return {"expected_observations": 0, "unexpected_observation": 1}.get(report["status"], 2)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=tuple(PROFILES))
    parser.add_argument("--native-root", type=Path)
    parser.add_argument("--native-manifest", type=Path)
    parser.add_argument("--wheel-directory", type=Path)
    parser.add_argument("--python-environment", type=Path)
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--stalled-child", type=Path)
    parser.add_argument("--managed", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args(argv)
    if not args.preflight_only and args.profile != "pgdg16-alias":
        parser.error("CVE-2026-6460: historical16.15 is preflight-only. Use pgdg16-alias for live runs.")
    if not all((args.native_root, args.native_manifest)):
        parser.error("native root and manifest are required for every route")
    if args.profile == "pgdg16-alias" and not all((args.wheel_directory, args.python_environment)):
        parser.error("candidate wheel directory and Python environment are required")
    if sum((bool(args.stalled_child), args.preflight_only, bool(args.evidence_dir))) != 1:
        parser.error("select exactly one of stalled child, preflight-only or a new evidence directory")
    inputs = ProfileInputs(args.profile, args.native_root, args.native_manifest, args.wheel_directory, args.python_environment)
    resource.setrlimit(resource.RLIMIT_FSIZE, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1073741824, 1073741824))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
    if args.preflight_only:
        try:
            print(json.dumps(verify_profile(inputs).provenance, sort_keys=True))
            return 0
        except (ValueError, OSError) as exc:
            print(f"Preflight rejected: {exc}", file=sys.stderr)
            return 2
    try:
        if args.stalled_child:
            return stalled_child(args.stalled_child, args.managed, inputs)
        return qualify(args)
    except (ValueError, OSError) as exc:
        print(f"Qualification rejected: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
