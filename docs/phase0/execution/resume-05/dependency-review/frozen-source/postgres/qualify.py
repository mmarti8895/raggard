"""Bounded RG-P0-DEPS-PG-05 observations, never dependency acceptance."""

import argparse
import asyncio
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import resource
import selectors
import signal
import socket
import subprocess
import sys
import threading
import time
import zipfile


EXPECTED_CASES = {
    "prepared-valid-0": "pass", "prepared-empty-0": "behavior_failure",
    "prepared-empty-None": "pass", "prepared-error-0": "behavior_failure",
    "prepared-error-None": "pass", "pool-cancel-waiting": "pass", "pool-cancel-query": "pass",
    "marker-reset-False-normal": "behavior_failure", "marker-reset-True-normal": "pass",
    "marker-reset-True-error": "pass", "marker-reset-True-cancel": "pass",
    "stalled-unclosed": "behavior_failure", "stalled-managed": "pass",
}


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


def process(command: list[str], env: dict, directory: Path, name: str, timeout: float) -> dict:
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


def stalled_child(socket_directory: Path, managed: bool) -> int:
    from psycopg_pool import AsyncConnectionPool

    socket_directory = socket_directory.resolve()
    if not socket_directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Silent peer must use the owned synthetic pg-lab root")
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
        pool = AsyncConnectionPool(f"host={socket_directory} port=55434 dbname=synthetic user=synthetic connect_timeout=10",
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
    directory = args.evidence_dir.resolve()
    if not directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Evidence must use the owned synthetic pg-lab root")
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    root = args.native_root.resolve(strict=True)
    binary = root / "usr/lib/postgresql/16/bin"
    library = root / "usr/lib/x86_64-linux-gnu"
    env = {"PATH": f"{binary}:/usr/bin:/bin", "LANG": "C.UTF-8", "LD_LIBRARY_PATH": str(library)}
    report = {"task_id": "RG-P0-DEPS-PG-05", "requirement_refs": ["CORE-009", "CORE-011", "CORE-012", "HUB-024"],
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
    try:
        manifest = json.loads(args.native_manifest.read_text())
        expected_packages = {"libpq5", "postgresql-16", "postgresql-client-16"}
        if {item["package"] for item in manifest["records"]} != expected_packages:
            raise ValueError("Native manifest omits required package identities")
        report["native_artifacts"] = []
        for item in manifest["records"]:
            path = Path(item["archive"])
            if item["version"] != "16.15-0ubuntu0.24.04.1" or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
                raise ValueError("Native archive identity mismatch")
            report["native_artifacts"].append(item)
        import psycopg
        from psycopg.conninfo import make_conninfo
        versions = {name: importlib.metadata.version(name) for name in ("psycopg", "psycopg-pool")}
        if versions != {"psycopg": "3.3.9", "psycopg-pool": "3.3.3"} or psycopg.pq.version() != 160015 or psycopg.pq.__impl__ != "python":
            raise ValueError("Wrong driver, pool or libpq implementation")
        report["identity"] = {"packages": versions, "libpq": psycopg.pq.version(), "implementation": psycopg.pq.__impl__,
                              "python": sys.version, "python_executable": sys.executable,
                              "postgres_sha256": digest(binary / "postgres"), "libpq_sha256": digest(library / "libpq.so.5.16")}
        report["identity"]["loaded_libpq"] = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})
        if report["identity"]["loaded_libpq"] != [str(library / "libpq.so.5.16")]:
            raise ValueError("The process did not load the retained libpq")
        report["identity"]["python_sources"] = []
        for distribution, wheel, members in [
            ("psycopg", "psycopg-3.3.9-py3-none-any.whl", ("psycopg/_preparing.py", "psycopg/connection.py", "psycopg/connection_async.py")),
            ("psycopg-pool", "psycopg_pool-3.3.3-py3-none-any.whl", ("psycopg_pool/pool_async.py",)),
        ]:
            wheel_path = root.parent / "artifacts/wheels" / wheel
            with zipfile.ZipFile(wheel_path) as archive:
                for member in members:
                    source = Path(importlib.metadata.distribution(distribution).locate_file(member))
                    if source.read_bytes() != archive.read(member):
                        raise ValueError("Installed driver/pool source differs from retained wheel")
                    report["identity"]["python_sources"].append({"path": str(source), "sha256": digest(source),
                                                                  "wheel": str(wheel_path), "wheel_sha256": digest(wheel_path)})
        thread_counts = subprocess.run(["ps", "-u", str(os.getuid()), "-L", "--no-headers"], capture_output=True, check=True).stdout.splitlines()
        nproc = len(thread_counts) + 64
        limits = ["prlimit", "--as=1073741824", "--cpu=60", "--nofile=256", f"--nproc={nproc}", "--fsize=268435456", "--"]
        report["bounds"] = {"address_space_bytes": 1073741824, "cpu_seconds": 60, "open_files": 256,
                            "user_threads_observed": len(thread_counts), "nproc": nproc,
                            "file_bytes": 268435456, "command_output_bytes_per_stream": 65536, "max_connections": 8,
                            "statement_timeout_ms": 5000, "lock_timeout_ms": 2000,
                            "live_cases_seconds": 45, "stalled_child_seconds": 3}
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
        dsn = make_conninfo(host=str(sockets), port=55433, dbname="postgres", user="raggard_eval", connect_timeout=3,
                           application_name="raggard_pg05_synthetic")
        with psycopg.connect(dsn, autocommit=True) as conn:
            identity = conn.execute("SELECT current_setting('server_version_num'), inet_server_addr(), current_user").fetchone()
            if identity != ("160015", None, "raggard_eval"):
                raise ValueError("Wrong server identity or TCP connection")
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
            record = process(limits + [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--stalled-child", str(directory / name),
                                       *( ["--managed"] if managed else [])], env, directory, name, 3)
            report["commands"].append(record)
            events = [json.loads(line) for line in (directory / record["stdout"]).read_text().splitlines()]
            status = check_stalled_connect(events, record["timed_out"], record["exit_code"])
            if record["output_limited"]:
                status = "setup_failure"
            report["cases"].append({"id": name, "expected": "pass" if managed else "behavior_failure", "status": status,
                                    "events": events, "process": record})
            write_json(directory / "evidence.json", report)
        report["status"] = check_suite(report["cases"])
    except Exception as exc:
        report["error"] = {"type": type(exc).__name__, "message": str(exc)}
    finally:
        if started or (data / "postmaster.pid").exists():
            stop = process(pg_ctl + ["-m", "fast", "-w", "-t", "10", "stop"], env, directory, "stop", 15)
            report["commands"].append(stop)
            if stop["exit_code"] or stop["timed_out"] or stop["output_limited"]:
                report["status"] = "setup_failure"
        report["shutdown"] = {"pidfile_absent": not (data / "postmaster.pid").exists(),
                              "postgres_socket_absent": not (sockets / ".s.PGSQL.55433").exists()}
        if not all(report["shutdown"].values()):
            report["status"] = "setup_failure"
        write_json(directory / "evidence.json", report)
    print(json.dumps({"status": report["status"], "evidence": str(directory / "evidence.json"), "cases": len(report["cases"])}))
    return {"expected_observations": 0, "unexpected_observation": 1}.get(report["status"], 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-root", type=Path)
    parser.add_argument("--native-manifest", type=Path)
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--stalled-child", type=Path)
    parser.add_argument("--managed", action="store_true")
    args = parser.parse_args()
    if args.stalled_child:
        raise SystemExit(stalled_child(args.stalled_child, args.managed))
    if not all((args.native_root, args.native_manifest, args.evidence_dir)):
        parser.error("native root, manifest and new evidence directory are required")
    resource.setrlimit(resource.RLIMIT_FSIZE, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1073741824, 1073741824))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
    raise SystemExit(qualify(args))
