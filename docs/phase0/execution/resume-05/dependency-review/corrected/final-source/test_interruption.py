"""Live SIGTERM regression with bounded fallback cleanup of its owned cluster."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time


def run(directory: Path) -> int:
    directory = directory.resolve()
    if not directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Interruption evidence must use the synthetic lab")
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    script = Path(__file__).with_name("qualify.py").resolve()
    native = Path("/tmp/raggard-resume-02/native-root")
    cluster = directory / "cluster"
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LD_LIBRARY_PATH": str(native / "usr/lib/x86_64-linux-gnu")}
    command = ["/tmp/raggard-resume-02/candidate-venv/bin/python", "-I", "-B", str(script),
               "--native-root", str(native), "--native-manifest",
               str(script.parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json"),
               "--evidence-dir", str(cluster)]
    record = {"argv": command, "environment": env, "script_sha256": hashlib.sha256(script.read_bytes()).hexdigest(),
              "trigger": "SIGTERM after a completed prepared case", "signal_sent": False}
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
                        child.terminate()
                        record["signal_sent"] = True
                        break
                time.sleep(0.005)
            child.wait(timeout=20)
            record["exit_code"] = child.returncode
            record["pidfile_after_exit"] = pidfile.exists()
            record["socket_after_exit"] = socket.exists()
            record["owned_process_after_exit"] = Path("/proc", str(record.get("owned_pid", 0))).exists()
            record["passed"] = (record["signal_sent"] and child.returncode == 143
                                and not record["pidfile_after_exit"] and not record["socket_after_exit"]
                                and not record["owned_process_after_exit"])
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=2)
            if pidfile.exists():
                lines = pidfile.read_text().splitlines()
                if lines[1] != str(cluster / "data"):
                    raise RuntimeError("Refusing cleanup of an unowned data directory")
                cleanup = subprocess.run([str(native / "usr/lib/postgresql/16/bin/pg_ctl"), "-D", str(cluster / "data"),
                                          "-m", "fast", "-w", "-t", "10", "stop"],
                                         env=env, capture_output=True, timeout=15)
                record["fallback_cleanup"] = {"exit_code": cleanup.returncode, "stdout": cleanup.stdout.decode(), "stderr": cleanup.stderr.decode()}
            record["final_pidfile_absent"] = not pidfile.exists()
            record["final_socket_absent"] = not socket.exists()
            (directory / "result.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    return 0 if record.get("passed") else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    raise SystemExit(run(parser.parse_args().evidence_dir))
