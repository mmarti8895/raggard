"""Summarize narrow filesystem and network observations from retained strace output."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


parser = argparse.ArgumentParser()
parser.add_argument("--trace", type=Path, required=True)
parser.add_argument("--evidence", type=Path, required=True)
args = parser.parse_args()
evidence = json.loads(args.evidence.read_text())
trace = args.trace.read_text().splitlines()
results = []
for run in evidence["results"]:
    marker = run["environment"]["DSPY_CACHEDIR"]
    matched = [line for line in trace if marker in line]
    calls = Counter()
    for line in matched:
        match = re.match(r"\d+\s+(\w+)\(", line)
        if match:
            calls[match[1]] += 1
    mutations = sum(count for name, count in calls.items() if name not in {"newfstatat", "stat", "statx", "lstat", "access"})
    control = run["scenario"] in {"default", "late-disable"}
    if control and mutations == 0:
        raise RuntimeError("Control scenario lacks cache activity: " + run["scenario"])
    if not control and mutations != 0:
        raise RuntimeError("Disabled-cache scenario accessed cache storage: " + run["scenario"])
    if control and calls["openat"] == 0:
        raise RuntimeError("Control scenario lacks a cache open: " + run["scenario"])
    results.append({"scenario": run["scenario"], "cache_path_syscalls": dict(calls),
                    "non_stat_cache_calls": mutations})
network = [line for line in trace if re.search(r"\b(connect|bind|sendto|sendmsg)\(", line)]
internet = [line for line in network if "AF_INET" in line]
if internet:
    raise RuntimeError("Trace contains a network operation with an Internet address")
summary = {"trace_sha256": hashlib.sha256(args.trace.read_bytes()).hexdigest(),
           "trace_bytes": args.trace.stat().st_size, "scenarios": results,
           "inet_connect_bind_send_calls": len(internet),
           "nscd_unix_connect_attempts": sum("/var/run/nscd/socket" in line for line in network),
           "other_local_calls": [line for line in network if "/var/run/nscd/socket" not in line],
           "limits": "Observed exact synthetic run only. Python audit hooks do not mediate native libc calls. No OS sandbox claim."}
print(json.dumps(summary, indent=2, sort_keys=True))
