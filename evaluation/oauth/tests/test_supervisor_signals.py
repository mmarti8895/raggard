"""Synthetic process-only cancellation tests; no network or provider access."""
import contextlib
import ctypes
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]

HARNESS = r'''
import importlib.util, json, os, signal, sys, time
from pathlib import Path
spec = importlib.util.spec_from_file_location("oauth_eval", sys.argv[1])
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
work = Path(sys.argv[2])
mode = sys.argv[3]
parent = os.getpid()
def original_handler(signum, frame):
    raise SystemExit(128 + signum)
signal.signal(signal.SIGTERM, original_handler)
signal.signal(signal.SIGINT, original_handler)
previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, set())
app._NETWORK_SECONDS = .1
real_fork = os.fork
def recorded_fork():
    if mode == "fork_failure":
        raise OSError("synthetic fork failure")
    pid = real_fork()
    if pid:
        (work / "pid").write_text(str(pid))
        if mode == "startup":
            os.kill(parent, signal.SIGTERM)
    return pid
app.os.fork = recorded_fork
def worker(**kwargs):
    if mode == "success":
        return {"outcome": "authorized_catalog", "cleanup": "confirmed"}
    if mode == "stubborn":
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    (work / "ready").touch()
    try:
        while True:
            time.sleep(.01)
    finally:
        (work / "cleanup").touch()
        if mode == "repeated":
            while not (work / "release").exists():
                time.sleep(.01)
        (work / "cleaned").touch()
app.run_smoke = worker
before_fds = len(list(Path("/proc/self/fd").iterdir()))
try:
    status = app._supervise(True, False, limit=5)
except OSError:
    if mode != "fork_failure":
        raise
    status = "fork_failed"
after_fds = len(list(Path("/proc/self/fd").iterdir()))
try:
    if mode == "fork_failure":
        raise ChildProcessError
    os.waitpid(int((work / "pid").read_text()), os.WNOHANG)
    reaped = False
except ChildProcessError:
    reaped = True
(work / "result").write_text(json.dumps({
    "status": status, "reaped": reaped, "fds_restored": before_fds == after_fds,
    "handlers_restored": all(signal.getsignal(sig) is original_handler for sig in (signal.SIGTERM, signal.SIGINT)),
    "mask_restored": signal.pthread_sigmask(signal.SIG_BLOCK, set()) == previous_mask,
}))
'''


@unittest.skipUnless(sys.platform == "linux", "Linux fork/subreaper regression coverage")
class SupervisorSignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Adopt failed-baseline orphans so every synthetic child can be reaped.
        cls.libc = ctypes.CDLL(None, use_errno=True)
        previous = ctypes.c_int()
        if cls.libc.prctl(37, ctypes.byref(previous), 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "PR_GET_CHILD_SUBREAPER")
        cls.previous_subreaper = previous.value
        if cls.libc.prctl(36, 1, 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "PR_SET_CHILD_SUBREAPER")

    @classmethod
    def tearDownClass(cls):
        cls.libc.prctl(36, cls.previous_subreaper, 0, 0, 0)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="oauth-signal-test-")
        self.work = Path(self.directory.name)
        self.process = None

    def tearDown(self):
        if self.process is not None:
            if self.process.poll() is None:
                self.process.kill()
            self.process.wait(timeout=3)
        pid_file = self.work / "pid"
        if pid_file.exists():
            pid = int(pid_file.read_text())
            # Only signal a remaining direct/adopted child, never a reused PID.
            try:
                child, _ = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                child = pid
            if not child:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
        if self.process is not None:
            self.process.communicate(timeout=3)
        self.directory.cleanup()

    def start(self, mode):
        self.process = subprocess.Popen(
            [sys.executable, "-c", HARNESS, str(ROOT / "oauth_eval.py"), str(self.work), mode],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
        )

    def wait_file(self, name):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if (self.work / name).exists():
                return
            if self.process.poll() is not None:
                break
            time.sleep(.01)
        self.fail(f"Supervisor did not reach {name}; exit={self.process.poll()}")

    def result(self):
        self.process.wait(timeout=4)
        self.assertEqual(self.process.returncode, 0)
        stdout, stderr = self.process.communicate(timeout=1)
        self.assertEqual(stderr, "")
        self.assertTrue((self.work / "result").exists(), stdout)
        result = json.loads((self.work / "result").read_text())
        self.assertTrue(result["reaped"])
        self.assertTrue(result["handlers_restored"])
        self.assertTrue(result["mask_restored"])
        self.assertTrue(result["fds_restored"])
        return result, stdout

    def test_sigterm_runs_child_cleanup_and_reaps(self):
        self.start("cooperative")
        self.wait_file("ready")
        self.process.terminate()
        result, _ = self.result()
        self.assertEqual(result["status"], 1)
        self.assertTrue((self.work / "cleaned").exists())

    def test_sigint_runs_child_cleanup_and_reaps(self):
        self.start("cooperative")
        self.wait_file("ready")
        self.process.send_signal(signal.SIGINT)
        result, _ = self.result()
        self.assertEqual(result["status"], 1)
        self.assertTrue((self.work / "cleaned").exists())

    def test_repeated_group_signals_preserve_child_cleanup(self):
        self.start("repeated")
        self.wait_file("ready")
        os.killpg(self.process.pid, signal.SIGINT)
        self.wait_file("cleanup")
        os.killpg(self.process.pid, signal.SIGTERM)
        os.killpg(self.process.pid, signal.SIGINT)
        (self.work / "release").touch()
        result, _ = self.result()
        self.assertEqual(result["status"], 1)
        self.assertTrue((self.work / "cleaned").exists())

    def test_failed_fork_restores_handlers_mask_and_fds(self):
        self.start("fork_failure")
        result, _ = self.result()
        self.assertEqual(result["status"], "fork_failed")

    def test_repeated_termination_does_not_interrupt_cleanup(self):
        self.start("repeated")
        self.wait_file("ready")
        self.process.terminate()
        self.wait_file("cleanup")
        self.process.terminate()
        self.process.send_signal(signal.SIGINT)
        (self.work / "release").touch()
        result, _ = self.result()
        self.assertEqual(result["status"], 1)
        self.assertTrue((self.work / "cleaned").exists())

    def test_stubborn_child_is_killed_and_reaped_within_grace_bound(self):
        self.start("stubborn")
        self.wait_file("ready")
        started = time.monotonic()
        self.process.terminate()
        result, stdout = self.result()
        self.assertEqual(result["status"], 1)
        self.assertLess(time.monotonic() - started, 3)
        self.assertIn('"outcome":"cancelled"', stdout)
        self.assertFalse((self.work / "cleaned").exists())

    def test_termination_during_fork_setup_reaps_child(self):
        self.start("startup")
        result, _ = self.result()
        self.assertEqual(result["status"], 1)

    def test_success_restores_handlers_and_mask(self):
        self.start("success")
        result, stdout = self.result()
        self.assertEqual(result["status"], 0)
        self.assertIn('"outcome": "authorized_catalog"', stdout)


if __name__ == "__main__":
    unittest.main()
