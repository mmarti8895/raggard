"""Exercise the trace-checking CLI with synthetic records under normal and optimized Python."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


parser = argparse.ArgumentParser()
parser.add_argument("--checker", type=Path, required=True)
parser.add_argument("--evidence-dir", type=Path, required=True)
args = parser.parse_args()
output = args.evidence_dir.resolve()
output.mkdir(parents=True, exist_ok=False, mode=0o700)
stat = '1 newfstatat(AT_FDCWD, "/synthetic/cache", {}, 0) = -1 ENOENT\n'
opened = '1 openat(AT_FDCWD, "/synthetic/cache/entry", O_WRONLY|O_CREAT, 0600) = 7\n'
mkdir = '1 mkdir("/synthetic/cache", 0700) = 0\n'
inet = '2 connect(4, {sa_family=AF_INET, sin_port=htons(443)}, 16) = 0\n'
inet6 = '2 connect(4, {sa_family=AF_INET6, sin6_port=htons(443)}, 28) = 0\n'
cases = [
    ("valid-disabled", "disabled-sync", stat, 0),
    ("valid-control", "default", opened, 0),
    ("forbidden-cache-open", "disabled-sync", opened, 1),
    ("missing-control-effects", "default", stat, 1),
    ("missing-control-open", "late-disable", mkdir, 1),
    ("forbidden-inet", "disabled-sync", stat + inet, 1),
    ("forbidden-inet6", "disabled-sync", stat + inet6, 1),
    ("original-combined-bypass", "disabled-sync", opened + inet, 1),
]
results = []
for optimized in (False, True):
    for name, scenario, trace, expected in cases:
        case_dir = output / (name + ("-optimized" if optimized else "-normal"))
        case_dir.mkdir(mode=0o700)
        (case_dir / "trace.log").write_text(trace)
        (case_dir / "evidence.json").write_text(json.dumps({"results": [
            {"scenario": scenario, "environment": {"DSPY_CACHEDIR": "/synthetic/cache"}}]}))
        argv = [sys.executable, "-I", "-B"] + (["-O"] if optimized else [])
        argv += [str(args.checker.resolve()), "--trace", str(case_dir / "trace.log"),
                 "--evidence", str(case_dir / "evidence.json")]
        run = subprocess.run(argv, env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                             capture_output=True, timeout=5, check=False)
        (case_dir / "stdout.log").write_bytes(run.stdout)
        (case_dir / "stderr.log").write_bytes(run.stderr)
        results.append({"case": name, "optimized": optimized, "argv": argv,
                        "exit_code": run.returncode, "expected_exit_code": expected,
                        "passed": run.returncode == expected})
evidence = {"checker_sha256": hashlib.sha256(args.checker.read_bytes()).hexdigest(), "results": results,
            "passed": sum(row["passed"] for row in results), "total": len(results)}
(output / "results.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
print(json.dumps({"passed": evidence["passed"], "total": evidence["total"]}))
sys.exit(0 if evidence["passed"] == evidence["total"] else 1)
