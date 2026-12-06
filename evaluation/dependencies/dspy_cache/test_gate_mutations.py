"""Ensure each denied-probe discriminator is independently covered without editing the real fixture."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


parser = argparse.ArgumentParser()
parser.add_argument("--evidence-dir", type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parent
output = args.evidence_dir.resolve()
output.mkdir(parents=True, exist_ok=False, mode=0o700)
source = (root / "test_dspy_cache.py").read_text()
mutations = [
    ("phase", 'self.phase == "dspy_import" and ', ''),
    ("event", 'event == "socket.bind" and ', ''),
    ("address", 'args[1] == ("::1", 0)\n', 'True\n'),
    ("family", 'int(args[0].family) == 10 and ', ''),
    ("type", 'int(args[0].type) == 1 and ', ''),
    ("protocol", 'and args[0].proto == 0\n', '\n'),
    ("function", 'and stack[-1]["function"] == "_has_ipv6"\n', '\n'),
    ("source", 'and stack[-1]["file"] == self.probe_source)', ')'),
    ("aggregate", 'return all(item["denied_import_ipv6_probe"] for item in self.denied_effects)', 'return True'),
    ("denial", 'raise RuntimeError("Forbidden external effect: " + event)', 'return'),
]
rows = []
for name, old, new in mutations:
    if source.count(old) != 1:
        raise RuntimeError("Mutation target is ambiguous: " + name)
    mutated = output / (name + ".py")
    mutated.write_text(source.replace(old, new))
    for optimized in (False, True):
        argv = [sys.executable, "-I", "-B"] + (["-O"] if optimized else [])
        argv += [str(root / "test_fixture_gates.py"), "--fixture", str(mutated)]
        run = subprocess.run(argv, env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                             capture_output=True, timeout=10, check=False)
        stem = name + ("-optimized" if optimized else "-normal")
        (output / (stem + ".stdout.log")).write_bytes(run.stdout)
        (output / (stem + ".stderr.log")).write_bytes(run.stderr)
        last_error = run.stderr.decode("utf-8", errors="replace").splitlines()[-1:]
        failure_type = last_error[0].partition(":")[0] if last_error else None
        rows.append({"mutation": name, "optimized": optimized, "argv": argv,
                     "exit_code": run.returncode, "failure_type": failure_type,
                     "detected": run.returncode == 1 and failure_type == "AssertionError",
                     "mutation_sha256": hashlib.sha256(mutated.read_bytes()).hexdigest()})
evidence = {"fixture_sha256": hashlib.sha256(source.encode()).hexdigest(), "results": rows,
            "detected": sum(row["detected"] for row in rows), "total": len(rows)}
(output / "results.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
print(json.dumps({"detected": evidence["detected"], "total": evidence["total"]}))
sys.exit(0 if evidence["detected"] == evidence["total"] else 1)
