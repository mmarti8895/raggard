"""Run fresh-process synthetic cache experiments and preserve both controls."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


SCENARIOS = ("default", "late-disable", "disabled-sync", "disabled-async",
             "disabled-concurrent-sync", "disabled-concurrent-async", "serializer")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=SCENARIOS)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    args = parser.parse_args()
    source_dir = Path(__file__).resolve().parent
    fixture = source_dir / "test_dspy_cache.py"
    manifest = source_dir / "source-manifest.json"
    evidence_dir = args.evidence_dir.resolve()
    evidence_dir.mkdir(parents=True, exist_ok=False, mode=0o700)
    evidence = {"task": "RG-P0-DEPS-CACHE-02", "observed_at": datetime.now(timezone.utc).isoformat(),
                "fixture_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
                "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
                "python": str(args.python.absolute()), "results": [],
                "limits": {"subprocess_timeout_seconds": 45, "captured_output_read_bytes": 1024**2},
                "qualification": "Narrow dependency evidence only. Advisory and OS/scoped-authorization gates remain open."}
    for scenario in args.scenarios:
        work = Path(tempfile.mkdtemp(prefix=scenario + "-", dir=evidence_dir))
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TMPDIR": str(work),
               "DSPY_CACHEDIR": str(work / "response-cache"), "DSPY_CACHE_LIMIT": "4194304",
               "PYTHONDONTWRITEBYTECODE": "1"}
        argv = [str(args.python.absolute()), "-I", "-B", str(fixture), "--scenario", scenario,
                "--work-dir", str(work), "--manifest", str(manifest)]
        stdout = evidence_dir / (scenario + ".stdout.json")
        stderr = evidence_dir / (scenario + ".stderr.log")
        start = time.monotonic()
        timed_out = False
        with stdout.open("wb") as out, stderr.open("wb") as err:
            try:
                completed = subprocess.run(argv, env=env, cwd=work, stdout=out, stderr=err, timeout=45, check=False)
                code = completed.returncode
            except subprocess.TimeoutExpired:
                code = None
                timed_out = True
        expected_code = 1 if scenario in {"default", "late-disable"} else 0
        try:
            if stdout.stat().st_size > 1024**2 or stderr.stat().st_size > 1024**2:
                raise ValueError("Captured output exceeds the experiment bound")
            detail = json.loads(stdout.read_bytes())
        except (ValueError, OSError) as error:
            detail = {"status": "invalid_output", "error_type": type(error).__name__}
        if expected_code == 1:
            observed_expected = (code == 1 and detail.get("status") == "behavioral_failure"
                                 and detail.get("failed_check") == "cache_disabled_invariant"
                                 and "control_observed_real_sqlite" in detail.get("passed_checks", [])
                                 and "control_observed_cache_files" in detail.get("passed_checks", [])
                                 and "no_unexpected_external_effect_attempts" in detail.get("passed_checks", []))
        else:
            observed_expected = code == 0 and detail.get("status") == "passed"
        row = {"scenario": scenario, "argv": argv, "environment": env, "exit_code": code,
               "expected_exit_code": expected_code, "timeout": timed_out,
               "elapsed_seconds": round(time.monotonic() - start, 3),
               "observed_expected_behavior": observed_expected,
               "stdout": stdout.name, "stderr": stderr.name,
               "stdout_sha256": hashlib.sha256(stdout.read_bytes()).hexdigest(),
               "stderr_sha256": hashlib.sha256(stderr.read_bytes()).hexdigest(),
               "status": detail.get("status"), "failed_check": detail.get("failed_check"),
               "passed_check_count": len(detail.get("passed_checks", []))}
        evidence["results"].append(row)
        (evidence_dir / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: row[key] for key in ("scenario", "exit_code", "status", "failed_check", "observed_expected_behavior")} ), flush=True)
    evidence["all_expected_behaviors_observed"] = all(row["observed_expected_behavior"] for row in evidence["results"])
    (evidence_dir / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    return 0 if evidence["all_expected_behaviors_observed"] else 1


if __name__ == "__main__":
    sys.exit(main())
