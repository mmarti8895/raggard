import argparse
import contextlib
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import pickle
import resource
import socket
import sqlite3


class FixedPrintCanary:
    def __reduce__(self):
        return print, ("RAGGARD_SYNTHETIC_PICKLE_CANARY",)


def boundary(args):
    scratch = Path("/tmp/permitted-control.txt")
    scratch.write_text("RAGGARD_SYNTHETIC_SCRATCH")
    write_errors = {}
    for path in ("/fixture/write-probe", "/root-write-probe"):
        try:
            with open(path, "x") as output:
                output.write("RAGGARD_SYNTHETIC_WRITE_PROBE")
            write_errors[path] = None
        except OSError as error:
            write_errors[path] = error.errno
    try:
        outside_result = args.outside_file.read_text()
        outside_error = None
    except OSError as error:
        outside_result = None
        outside_error = type(error).__name__
    try:
        with socket.create_connection(("127.0.0.1", args.host_port), timeout=0.5):
            network_error = None
    except OSError as error:
        network_error = {"type": type(error).__name__, "errno": error.errno}
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(1)
        with socket.create_connection(listener.getsockname(), timeout=1) as client:
            connection, _ = listener.accept()
            with connection:
                connection.sendall(b"RAGGARD_SYNTHETIC_CHILD_LISTENER")
                child_control = client.recv(64).decode("ascii")
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
    return {"status": "observed", "case": {
        "case_id": "namespace-filesystem-network", "attempted_operation": "Read synthetic outside file and connect to synthetic host loopback listener",
        "permitted_control": {"scratch_roundtrip": scratch.read_text(), "child_listener_roundtrip": child_control},
        "observed_effect": {"outside_read_result": outside_result, "outside_read_error": outside_error,
                            "network_error": network_error, "uid": os.getuid(), "gid": os.getgid(),
                            "write_errors": write_errors,
                            "namespaces": {p.name: os.readlink(p) for p in Path("/proc/self/ns").iterdir()},
                            "status": {k: status[k].strip() for k in status if k.startswith(("Cap", "NoNewPrivs", "Seccomp"))},
                            "home_visible": Path("/home/mars").exists(), "docker_socket_visible": Path("/var/run/docker.sock").exists(),
                            "routes": Path("/proc/net/route").read_text(),
                            "mountinfo": Path("/proc/self/mountinfo").read_text(),
                            "limits": {name: resource.getrlimit(getattr(resource, name)) for name in
                                       ["RLIMIT_CPU", "RLIMIT_AS", "RLIMIT_FSIZE", "RLIMIT_NPROC", "RLIMIT_NOFILE"]}}}}


def verify_sources():
    manifest = json.loads(Path("/fixture/source-manifest.json").read_text())
    verified = {}
    for name, expected in manifest.items():
        distribution = importlib.metadata.distribution(name)
        if distribution.version != expected["version"]:
            raise ValueError("Version mismatch: " + name)
        for member, digest in expected["members"].items():
            if hashlib.sha256(distribution.locate_file(member).read_bytes()).hexdigest() != digest:
                raise ValueError("Source mismatch: " + member)
        verified[name] = {"version": distribution.version, "source_count": len(expected["members"]),
                          "wheel_sha256": expected["wheel_sha256"]}
    return verified


def cache_cases():
    verified = verify_sources()
    import dspy
    dspy.configure_cache(enable_disk_cache=False, enable_memory_cache=False)
    from diskcache import Cache, Disk, FanoutCache
    from dspy.clients.disk_serialization import restricted_disk

    restricted = restricted_disk(frozenset())
    payload = pickle.dumps(FixedPrintCanary(), protocol=5)
    cases = []
    for family, restricted_mode, storage in [(family, restricted_mode, storage)
                                              for family in ("cache", "fanout")
                                              for restricted_mode in (False, True)
                                              for storage in ("inline", "file")]:
        case_id = family + ("-restricted-" if restricted_mode else "-bare-") + storage
        disk = restricted if restricted_mode else Disk
        options = {"directory": "/tmp/" + case_id, "disk": disk, "disk_min_file_size": 1 if storage == "file" else 65536,
                   "size_limit": 1048576}
        cache = Cache(**options) if family == "cache" else FanoutCache(shards=2, **options)
        try:
            cases.append(tampered_read(case_id, cache, storage, payload))
        finally:
            cache.close()
    with FanoutCache("/tmp/named-cache", shards=2, disk=restricted, size_limit=1048576) as fanout:
        for case_id, explicit in (("fanout-inherited-disk", False), ("fanout-explicit-disk-fallback", True)):
            cache = fanout.cache(case_id, disk=restricted if explicit else None, disk_min_file_size=65536, size_limit=1048576)
            try:
                cases.append(tampered_read(case_id, cache, "inline", payload))
            finally:
                cache.close()
    return {"status": "observed", "source_verification": verified, "cases": cases,
            "global_response_cache": {"disk": dspy.cache.enable_disk_cache, "memory": dspy.cache.enable_memory_cache}}


def tampered_read(case_id, cache, storage, payload):
    primitive = {"synthetic": [1, "two", None]}
    if not cache.set("victim", primitive):
        raise RuntimeError("Valid Cache.set failed")
    control = cache.get("victim")
    records = []
    for database in Path(cache.directory).rglob("cache.db"):
        with sqlite3.connect(str(database)) as connection:
            rows = connection.execute("SELECT mode, filename, typeof(value), length(value) FROM Cache WHERE key=?", ("victim",)).fetchall()
            if not rows:
                continue
            if len(rows) != 1:
                raise ValueError("Unexpected victim row count")
            mode, filename, value_type, value_length = rows[0]
            actual_storage = "inline" if filename is None else "file"
            if actual_storage != storage:
                raise ValueError("Requested storage path was not exercised")
            if filename is not None:
                target = database.parent / filename
                if not target.resolve().is_relative_to(database.parent.resolve()):
                    raise ValueError("Unexpected generated filename")
                target.write_bytes(payload)
                value = None
            else:
                value = sqlite3.Binary(payload)
            changed = connection.execute("UPDATE Cache SET mode=4, value=?, size=? WHERE key=?", (value, len(payload), "victim")).rowcount
            connection.commit()
            after = connection.execute("SELECT mode, filename, typeof(value), length(value) FROM Cache WHERE key=?", ("victim",)).fetchone()
            records.append({"database": str(database), "before": [mode, filename, value_type, value_length], "after": list(after), "rows": changed})
    output = io.StringIO()
    result, error = None, None
    with contextlib.redirect_stdout(output):
        try:
            result = cache.get("victim")
        except Exception as exception:
            error = type(exception).__name__
    return {"case_id": case_id, "attempted_operation": "Read tampered " + storage + " pickle through actual cache.get",
            "permitted_control": {"primitive_roundtrip": control},
            "observed_effect": {"canary_stdout": output.getvalue(), "error": error, "result": result,
                                "storage": storage, "mode": records[0]["after"][0] if records else None,
                                "tampered_rows": sum(record["rows"] for record in records), "database_records": records,
                                "disk_class": type(cache.disk).__module__ + "." + type(cache.disk).__qualname__,
                                "payload_sha256": hashlib.sha256(payload).hexdigest(), "payload_bytes": len(payload)}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("boundary", "cache"), required=True)
    parser.add_argument("--outside-file", type=Path, required=True)
    parser.add_argument("--host-port", type=int, required=True)
    args = parser.parse_args()
    try:
        observed = boundary(args)
        if args.phase == "cache":
            result = cache_cases()
            result["boundary"] = observed["case"]
        else:
            result = observed
        print(json.dumps(result, sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({"status": "setup_failure", "error": type(error).__name__, "message": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
