"""Live explicit-profile signal regression with owned-cluster fallback cleanup."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import signal
import sys
import time


spec = importlib.util.spec_from_file_location("interruption_qualification", Path(__file__).with_name("qualify.py").resolve())
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)


def run(args) -> int:
    inputs = pg.ProfileInputs(args.profile, args.native_root, args.native_manifest,
                              args.wheel_directory, args.python_environment)
    command = pg.profile_command(inputs, args.python_executable)
    verified = pg.verify_profile(inputs) if args.profile == "pgdg16-alias" else None
    directory = args.evidence_dir.resolve()
    signum = getattr(signal, args.signal)
    if not directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Interruption evidence must use the synthetic lab")
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    script = Path(__file__).with_name("qualify.py").resolve()
    native = args.native_root.resolve(strict=True)
    cluster = directory / "cluster"
    if verified is not None:
        env = pg.python_process_environment(verified)
        cleanup_env = pg.native_environment(verified)
    else:
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LD_LIBRARY_PATH": str(native / "usr/lib/x86_64-linux-gnu")}
        cleanup_env = env
    command += ["--evidence-dir", str(cluster)]
    record = {"argv": command, "environment": env, "script_sha256": hashlib.sha256(script.read_bytes()).hexdigest(),
              "profile": args.profile, "trigger": f"{args.signal} after a completed prepared case",
              "signal_number": signum, "signal_sent": False}
    pidfile = cluster / "data/postmaster.pid"
    socket = cluster / "socket/.s.PGSQL.55433"
    with (directory / "stdout.log").open("xb") as out, (directory / "stderr.log").open("xb") as err:
        child = subprocess.Popen(command, env=env, stdout=out, stderr=err, start_new_session=True)
        try:
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline and child.poll() is None:
                evidence = cluster / "evidence.json"
                if evidence.exists():
                    try:
                        report = json.loads(evidence.read_text())
                    except json.JSONDecodeError:
                        continue
                    if report.get("cases"):
                        record["cases_before_signal"] = len(report["cases"])
                        record["owned_pid"] = int(pidfile.read_text().splitlines()[0])
                        child.send_signal(signum)
                        record["signal_sent"] = True
                        break
                time.sleep(0.005)
            child.wait(timeout=20)
            record["exit_code"] = child.returncode
            record["pidfile_after_exit"] = pidfile.exists()
            record["socket_after_exit"] = socket.exists()
            record["owned_process_after_exit"] = Path("/proc", str(record.get("owned_pid", 0))).exists()
            final_report = json.loads((cluster / "evidence.json").read_text())
            record["reported_status"] = final_report.get("status")
            record["reported_shutdown"] = final_report.get("shutdown")
            record["passed"] = (record["signal_sent"] and child.returncode == 128 + signum
                                and final_report.get("status") == "interrupted"
                                and final_report.get("interruption_signal") == signum
                                and final_report.get("shutdown") == {"pidfile_absent": True, "postgres_socket_absent": True, "owned_process_absent": True}
                                and not record["pidfile_after_exit"] and not record["socket_after_exit"]
                                and not record["owned_process_after_exit"])
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    record["forced_kill"] = True
                    record["passed"] = False
                    child.kill()
                    child.wait(timeout=2)
            if pidfile.exists():
                lines = pidfile.read_text().splitlines()
                if lines[1] != str(cluster / "data"):
                    raise RuntimeError("Refusing cleanup of an unowned data directory")
                cleanup = subprocess.run([str(native / "usr/lib/postgresql/16/bin/pg_ctl"), "-D", str(cluster / "data"),
                                          "-m", "fast", "-w", "-t", "10", "stop"],
                                         env=cleanup_env, capture_output=True, timeout=15)
                record["fallback_cleanup"] = {"exit_code": cleanup.returncode, "stdout": cleanup.stdout.decode(), "stderr": cleanup.stderr.decode()}
            record["final_pidfile_absent"] = not pidfile.exists()
            record["final_socket_absent"] = not socket.exists()
            (directory / "result.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    return 0 if record.get("passed") else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--profile", required=True, choices=("historical16.15", "pgdg16-alias"))
    parser.add_argument("--signal", required=True, choices=("SIGTERM", "SIGINT"))
    parser.add_argument("--native-root", type=Path, required=True)
    parser.add_argument("--native-manifest", type=Path, required=True)
    parser.add_argument("--python-executable", type=Path, required=True)
    parser.add_argument("--wheel-directory", type=Path)
    parser.add_argument("--python-environment", type=Path)
    args = parser.parse_args()
    if args.profile == "pgdg16-alias" and not all((args.wheel_directory, args.python_environment)):
        parser.error("Candidate wheel directory and Python environment are required")
    raise SystemExit(run(args))
