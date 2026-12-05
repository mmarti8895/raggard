"""Record only nonsecret kernel state from credential-free child processes."""

from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


base = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("guard_tests", base / "test_memory_guard.py")
tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)

positive = """
existing = mmap.mmap(-1, 1024 * 1024,
    flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
existing[0] = 23
evidence = protect_process()
current_mapping_locked_kib = mapping_locked_kib(existing)
before_kib = locked_kib()
future = mmap.mmap(-1, 1024 * 1024,
    flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
future[0] = 42
after_kib = locked_kib()
print(json.dumps({
    'guard_evidence': evidence,
    'effective_core_limits': resource.getrlimit(resource.RLIMIT_CORE),
    'effective_dumpable': ctypes.CDLL(None).prctl(3, 0, 0, 0, 0),
    'current_mapping_locked_kib': current_mapping_locked_kib,
    'future_mapping_locked_kib': mapping_locked_kib(future),
    'future_locked_kib_delta': after_kib - before_kib,
    'resume_device': Path('/sys/power/resume').read_text().strip(),
    'memlock_limit_bytes': resource.getrlimit(resource.RLIMIT_MEMLOCK),
}))
"""
denied = """
resource.setrlimit(resource.RLIMIT_MEMLOCK, (0, 0))
print(json.dumps(attempt()))
"""
report = {
    "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
    "credentials_received": False,
    "network_requests": 0,
    "host_settings_changed": False,
}
for label, code in (("positive", positive), ("zero_memlock", denied)):
    child = subprocess.run(
        [sys.executable, "-I", "-B", "-c", tests.PRELUDE + code],
        text=True, capture_output=True, timeout=15, check=True,
    )
    if child.stderr:
        raise RuntimeError("Unexpected child diagnostic")
    report[label] = json.loads(child.stdout)

destination = base / "evidence" / "kernel-observations.json"
destination.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
