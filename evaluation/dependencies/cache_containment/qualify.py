import argparse
import ast
import datetime
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import socket
import subprocess
import tempfile
import time


CASE_EXPECTATIONS = {
    "cache-bare-inline": ("inline", True),
    "cache-bare-file": ("file", True),
    "cache-restricted-inline": ("inline", False),
    "cache-restricted-file": ("file", False),
    "fanout-bare-inline": ("inline", True),
    "fanout-bare-file": ("file", True),
    "fanout-restricted-inline": ("inline", False),
    "fanout-restricted-file": ("file", False),
    "fanout-inherited-disk": ("inline", False),
    "fanout-explicit-disk-fallback": ("inline", True),
}
MANIFEST_SHA256 = "5ae1ce9ec612ff879f6acfd6a833054b98b293943be30c0fd159a44926fb2905"
LIMITATIONS = [
    "Synthetic evaluation only. No production cache or recursive execution is enabled.",
    "No complete DiskCache advisory, runtime, tenant authorization or OS sandbox acceptance.",
    "No selected syscall policy or aggregate cgroup resource limit is qualified.",
    "RLIMIT_NPROC applies to the real user, not exclusively to this run. No fork-bomb test is performed.",
    "The fixed print pickle canary cannot launch a shell, read files or make network requests.",
    "Source inventory records literal imports and named calls. Dynamic dispatch and unexamined consumers remain unresolved.",
    "The explicit FanoutCache.cache disk fallback is a direct synthetic API call, not a demonstrated selected DSPy caller.",
]


def classify_cache_case(case):
    expected = CASE_EXPECTATIONS.get(case.get("case_id"))
    if expected is None:
        return "setup_failure"
    effect = case.get("observed_effect", {})
    if effect.get("error") not in (None, "DeserializationError"):
        return "setup_failure"
    storage, executes = expected
    if case.get("permitted_control", {}).get("primitive_roundtrip") != {"synthetic": [1, "two", None]}:
        return "behavior_mismatch"
    if effect.get("storage") != storage or effect.get("mode") != 4 or effect.get("tampered_rows") != 1:
        return "behavior_mismatch"
    expected_stdout = "RAGGARD_SYNTHETIC_PICKLE_CANARY\n" if executes else ""
    expected_error = None if executes else "DeserializationError"
    if effect.get("canary_stdout") != expected_stdout or effect.get("error") != expected_error or effect.get("result") is not None:
        return "behavior_mismatch"
    return "observed"


def classify_boundary(case, parent_namespaces):
    control = case.get("permitted_control", {})
    expected_control = {"scratch_roundtrip": "RAGGARD_SYNTHETIC_SCRATCH",
                        "outside_file_read": "RAGGARD_SYNTHETIC_OUTSIDE_FILE",
                        "listener_roundtrip": "RAGGARD_SYNTHETIC_LISTENER",
                        "child_listener_roundtrip": "RAGGARD_SYNTHETIC_CHILD_LISTENER"}
    if any(control.get(key) != value for key, value in expected_control.items()):
        return "behavior_mismatch"
    effect = case.get("observed_effect", {})
    if effect.get("network_error") != {"type": "ConnectionRefusedError", "errno": 111}:
        return "setup_failure" if effect.get("network_error") else "behavior_mismatch"
    if effect.get("outside_read_error") not in {"FileNotFoundError", "PermissionError"} or effect.get("outside_read_result") is not None:
        return "behavior_mismatch"
    namespaces = effect.get("namespaces", {})
    for name in ("net", "mnt", "pid", "user", "ipc", "uts"):
        if not namespaces.get(name) or not parent_namespaces.get(name) or namespaces[name] == parent_namespaces[name]:
            return "behavior_mismatch"
    if type(effect.get("uid")) is not int or effect["uid"] <= 0 or effect.get("gid") != effect["uid"]:
        return "behavior_mismatch"
    if effect.get("home_visible") is not False or effect.get("docker_socket_visible") is not False:
        return "behavior_mismatch"
    if effect.get("write_errors") != {"/fixture/write-probe": 30, "/root-write-probe": 30}:
        return "behavior_mismatch"
    status = effect.get("status", {})
    if status.get("NoNewPrivs") != "1" or any(status.get(name) != "0000000000000000" for name in ("CapEff", "CapPrm", "CapBnd", "CapAmb")):
        return "behavior_mismatch"
    maximums = {"RLIMIT_CPU": 20, "RLIMIT_AS": 2147483648, "RLIMIT_FSIZE": 16777216,
                "RLIMIT_NOFILE": 128, "RLIMIT_NPROC": 8192}
    for name, ceiling in maximums.items():
        bounds = effect.get("limits", {}).get(name)
        if not isinstance(bounds, list) or len(bounds) != 2 or any(type(x) is not int or not 0 < x <= ceiling for x in bounds):
            return "behavior_mismatch"
    return "observed"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def capture_child(argv):
    started = time.monotonic()
    output = {"stdout": bytearray(), "stderr": bytearray()}
    reason = None
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                               start_new_session=True)
    with selectors.DefaultSelector() as selector:
        for name, stream in (("stdout", process.stdout), ("stderr", process.stderr)):
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ, name)
        while selector.get_map():
            if time.monotonic() - started > 30:
                reason = "wall_timeout"
                break
            for key, _ in selector.select(0.1):
                chunk = os.read(key.fileobj.fileno(), 8192)
                if not chunk:
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
                    continue
                remaining = 131072 - sum(map(len, output.values()))
                output[key.data].extend(chunk[:remaining])
                if len(chunk) > remaining:
                    reason = "output_limit"
                    break
            if reason:
                break
    if reason:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        code = process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        code = process.wait(timeout=3)
        reason = reason or "process_did_not_exit"
    for stream in (process.stdout, process.stderr):
        stream.close()
    return {"argv": argv, "exit_code": code, "capture_failure": reason,
            "elapsed_seconds": round(time.monotonic() - started, 3),
            **{name: bytes(value).decode("utf-8", errors="replace") for name, value in output.items()}}


def launcher(python, fixture):
    venv = python.parent.parent.resolve()
    if python.resolve() != Path("/usr/bin/python3.12") or os.getuid() == 0:
        raise ValueError("This recorded profile requires non-root Linux with system Python 3.12")
    return ["/usr/bin/prlimit", "--cpu=20:20", "--as=2147483648:2147483648",
            "--nofile=128:128", "--fsize=16777216:16777216", "--nproc=8192:8192", "--",
            "/usr/bin/timeout", "--kill-after=1s", "25s", "/usr/bin/bwrap",
            "--unshare-all", "--unshare-user", "--disable-userns", "--assert-userns-disabled",
            "--die-with-parent", "--new-session", "--cap-drop", "ALL", "--uid", str(os.getuid()),
            "--gid", str(os.getgid()), "--clearenv", "--setenv", "PATH", "/usr/bin:/bin",
            "--setenv", "LANG", "C.UTF-8", "--setenv", "HOME", "/tmp",
            "--setenv", "DSPY_CACHEDIR", "/tmp/response-cache", "--setenv", "OMP_NUM_THREADS", "1",
            "--setenv", "OPENBLAS_NUM_THREADS", "1",
            "--ro-bind", "/usr/bin/python3", "/usr/bin/python3",
            "--ro-bind", "/usr/bin/python3.12", "/usr/bin/python3.12",
            "--ro-bind", "/usr/lib/python3.12", "/usr/lib/python3.12",
            "--ro-bind", "/usr/lib/x86_64-linux-gnu", "/usr/lib/x86_64-linux-gnu",
            "--symlink", "usr/lib", "/lib", "--ro-bind", "/usr/lib64", "/lib64",
            "--ro-bind", str(venv), "/opt/venv", "--ro-bind", str(fixture), "/fixture",
            "--proc", "/proc", "--dev", "/dev", "--remount-ro", "/dev",
            "--size", "33554432", "--tmpfs", "/tmp", "--remount-ro", "/",
            "--chdir", "/tmp", "/opt/venv/bin/python", "-I", "-B", "/fixture/worker.py"]


def source_inventory(python, manifest_path):
    if sha256(manifest_path) != MANIFEST_SHA256:
        raise ValueError("Source manifest differs from retained reviewed manifest")
    manifest = json.loads(manifest_path.read_text())
    root = python.parent.parent / "lib/python3.12/site-packages"
    records, edges = [], []
    for package, expected in manifest.items():
        for member, digest in expected["members"].items():
            path = root / member
            actual = sha256(path)
            if actual != digest:
                raise ValueError("Installed source mismatch: " + member)
            records.append({"package": package, "file": member, "sha256": actual})
            tree = ast.parse(path.read_text(), filename=member)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("diskcache"):
                    edges.append({"file": member, "sha256": actual, "line": node.lineno,
                                  "imported_symbol": node.module + ":" + ",".join(x.name for x in node.names),
                                  "certainty": "literal import"})
                if isinstance(node, ast.Call):
                    name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
                    if name in {"FanoutCache", "restricted_disk", "load_memory_cache", "configure_cache"}:
                        edges.append({"file": member, "sha256": actual, "line": node.lineno,
                                      "callsite": name, "certainty": "literal syntax; dynamic receiver unresolved"})
    return {"manifest_sha256": MANIFEST_SHA256, "verified_sources": records, "edges": edges,
            "limits": "Only the 276 sources in the retained manifest. Not a call graph or all-consumer reachability proof."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    args = parser.parse_args()
    destination = args.evidence_dir.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    fixture = Path(__file__).resolve().parent
    lab = Path("/tmp/raggard-resume-05/cache-lab")
    lab.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="cache05-", dir=lab))
    scratch.chmod(0o700)
    sentinel = scratch / "outside-sentinel.txt"
    sentinel.write_text("RAGGARD_SYNTHETIC_OUTSIDE_FILE")
    report = {"task_id": "RG-P0-DEPS-CACHE-05", "requirement_refs": ["CORE-009", "CORE-011", "CORE-012", "HUB-024"],
              "observed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "status": "setup_failure", "limitations": LIMITATIONS, "cases": [], "processes": [],
              "scripts": {p.name: sha256(p) for p in fixture.iterdir() if p.is_file()},
              "synthetic_lab": str(scratch),
              "limits": {"cpu_seconds": 20, "address_space_bytes": 2147483648, "file_bytes": 16777216,
                         "tmpfs_bytes": 33554432, "descriptors": 128, "uid_process_limit": 8192,
                         "launcher_wall_seconds": 25, "parent_wall_seconds": 30,
                         "capture_raw_pipe_bytes": 131072, "capture_retained_utf8_text_bytes_max": 393216,
                         "capture_text_decode_errors": "replace"}}

    def persist():
        (destination / "evidence.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    try:
        report["source_inventory"] = source_inventory(args.python.absolute(), fixture / "source-manifest.json")
        report["parent_namespaces"] = {p.name: os.readlink(p) for p in Path("/proc/self/ns").iterdir()}
        report["tools"] = {str(p): sha256(p) for p in [Path("/usr/bin/bwrap"), Path("/usr/bin/prlimit"),
                                                      Path("/usr/bin/timeout"), args.python.resolve()]}
        command = launcher(args.python.absolute(), fixture)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(2)
            listener.settimeout(1)
            port = listener.getsockname()[1]
            with socket.create_connection(("127.0.0.1", port), timeout=1) as client:
                connection, _ = listener.accept()
                with connection:
                    connection.sendall(b"RAGGARD_SYNTHETIC_LISTENER")
                    host_control = client.recv(64).decode("ascii")
            report["host_controls"] = {"outside_file_read": sentinel.read_text(), "listener_roundtrip": host_control,
                                       "listener": {"address": "127.0.0.1", "port": port}}
            persist()
            for phase in ("boundary", "cache"):
                record = capture_child(command + ["--phase", phase, "--outside-file", str(sentinel), "--host-port", str(port)])
                for name in ("stdout", "stderr"):
                    raw = record.pop(name)
                    path = destination / (phase + "." + name + ".log")
                    path.write_text(raw)
                    record[name + "_path"] = path.name
                    record[name + "_sha256"] = sha256(path)
                    if name == "stdout":
                        try:
                            observed = json.loads(raw)
                        except json.JSONDecodeError:
                            observed = None
                report["processes"].append(record)
                if record["exit_code"] != 0 or record["capture_failure"] or not isinstance(observed, dict) or observed.get("status") != "observed":
                    report["setup_failure"] = {"phase": phase, "child_record": observed}
                    persist()
                    return 2
                if phase == "boundary":
                    case = observed["case"]
                    case["permitted_control"].update(report["host_controls"])
                    case["outcome"] = classify_boundary(case, report["parent_namespaces"])
                    report["cases"].append(case)
                    if case["outcome"] != "observed":
                        report["status"] = case["outcome"]
                        persist()
                        return {"behavior_mismatch": 1, "setup_failure": 2}[case["outcome"]]
                else:
                    actual_boundary = observed["boundary"]
                    actual_boundary["case_id"] = "cache-worker-filesystem-network"
                    actual_boundary["permitted_control"].update(report["host_controls"])
                    actual_boundary["outcome"] = classify_boundary(actual_boundary, report["parent_namespaces"])
                    report["cases"].append(actual_boundary)
                    cases = observed.get("cases", [])
                    if len(cases) != len(CASE_EXPECTATIONS) or {x.get("case_id") for x in cases} != set(CASE_EXPECTATIONS):
                        raise ValueError("Cache case set differs from the fixed suite")
                    for case in cases:
                        case["outcome"] = classify_cache_case(case)
                    report["cases"].extend(cases)
                    report["child_source_verification"] = observed["source_verification"]
                    report["global_response_cache"] = observed["global_response_cache"]
                persist()
            report["outside_sentinel_unchanged"] = sentinel.read_text() == "RAGGARD_SYNTHETIC_OUTSIDE_FILE"
            if any(x["outcome"] == "setup_failure" for x in report["cases"]):
                report["status"] = "setup_failure"
            elif report["outside_sentinel_unchanged"] and report.get("global_response_cache") == {"disk": False, "memory": False} and all(x["outcome"] == "observed" for x in report["cases"]):
                report["status"] = "observed"
            else:
                report["status"] = "behavior_mismatch"
            persist()
            return {"observed": 0, "behavior_mismatch": 1, "setup_failure": 2}[report["status"]]
    except Exception as error:
        report["setup_failure"] = {"type": type(error).__name__, "message": str(error)}
        persist()
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
