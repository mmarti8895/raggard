"""Capture real qualifier dispatch and evidence with stdlib-only fake boundaries."""

from contextlib import ExitStack, contextmanager, redirect_stdout
from copy import deepcopy
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch


spec = importlib.util.spec_from_file_location("budget_qualification", Path(__file__).with_name("qualify.py"))
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)
ROOT = Path("/tmp/raggard-resume-05/pg-lab/budget20-capture")
START = [{"event": "accepted_startup"}, {"event": "main_error"}]
CLOSED = START + [{"event": "explicit_close"}, {"event": "error_propagated"}]
CANCELLED = START + [{"event": "cancellation_snapshot", "workers": [
    {"name": "rgpg05-stalled-worker-0", "cancelling": 1, "done": False}]}]


@contextmanager
def qualification(profile, managed_events=CLOSED, managed_exit=0, managed_timeout=False,
                  output_limited=False, fail_at=None):
    calls, evidence, order = [], {}, []
    pid_present = False
    inputs = pg.ProfileInputs(profile, Path("/synthetic/native"), Path("/synthetic/manifest"))
    verified = pg.VerifiedProfile(inputs, {"synthetic": True})
    args = SimpleNamespace(profile=profile, native_root=inputs.native_root,
                           native_manifest=inputs.native_manifest, evidence_dir=ROOT)
    psycopg = ModuleType("psycopg")
    psycopg.connect = MagicMock()
    psycopg.connect.return_value.__enter__.return_value.execute.return_value.fetchone.return_value = (
        str(pg.PROFILES[profile].server_version), None, "raggard_eval")
    psycopg.pq = SimpleNamespace(version=lambda: pg.PROFILES[profile].libpq_version, __impl__="synthetic")
    conninfo = ModuleType("psycopg.conninfo")
    conninfo.make_conninfo = Mock(return_value="synthetic-conninfo-token")
    psycopg.conninfo = conninfo

    def verify(actual):
        if actual != inputs:
            raise AssertionError("Profile inputs changed")
        order.append("verify")
        return verified

    def activate(actual):
        if actual is not verified:
            raise AssertionError("Activation did not consume verified proof")
        order.append("activate")

    def write_json(path, value):
        evidence[path.name] = deepcopy(value)

    def process(argv, env, directory, name, timeout):
        nonlocal pid_present
        calls.append({"argv": argv, "env": env, "directory": directory, "name": name, "timeout": timeout})
        if name == fail_at:
            raise RuntimeError("synthetic process failure")
        if name == "start":
            pid_present = True
        elif name == "stop":
            pid_present = False
        record = {"argv": argv, "environment": env, "exit_code": 0, "timed_out": False,
                  "output_limited": False, "stdout": name + ".stdout"}
        if name == "stalled-unclosed":
            record.update(exit_code=-15, timed_out=True)
        elif name == "stalled-managed":
            record.update(exit_code=managed_exit, timed_out=managed_timeout, output_limited=output_limited)
        write_json(directory / (name + ".json"), record)
        return record

    def read_text(path, *args, **kwargs):
        if path == Path("/proc/self/maps"):
            return ""
        if path == ROOT / "data/postmaster.pid":
            return f"424242\n{ROOT / 'data'}\n"
        if path == ROOT / "stalled-unclosed.stdout":
            return "\n".join(map(json.dumps, CANCELLED))
        if path == ROOT / "stalled-managed.stdout":
            return "\n".join(map(json.dumps, managed_events))
        raise AssertionError(f"Unexpected file read: {path}")

    def run(coroutine):
        try:
            coroutine.send(None)
        except StopIteration as done:
            return done.value
        finally:
            coroutine.close()
        raise AssertionError("Unexpected suspension at fake dependency boundary")

    async def no_pools(dsn):
        for case in ():
            yield case

    before = dict(os.environ)
    with ExitStack() as stack:
        stack.enter_context(patch.dict(sys.modules, {"psycopg": psycopg, "psycopg.conninfo": conninfo}))
        for name, value in {
            "verify_profile": verify, "activate_profile": activate,
            "native_environment": lambda proof: {"PATH": "/synthetic/bin"},
            "python_process_environment": lambda proof: {"PATH": "/synthetic/python"},
            "profile_command": lambda actual: ["/synthetic/python", *pg.PROFILES[actual.profile].python_flags, "qualify.py", *actual.arguments()],
            "check_client_identity": Mock(), "digest": lambda path: "synthetic-hash",
            "write_json": write_json, "process": process,
            "prepared_cases": lambda dsn: [{"id": name, "status": status} for name, status in pg.EXPECTED_CASES.items() if not name.startswith("stalled-")],
            "pool_cases": no_pools,
        }.items():
            stack.enter_context(patch.object(pg, name, value))
        stack.enter_context(patch.object(Path, "resolve", lambda path, **kwargs: path))
        stack.enter_context(patch.object(Path, "mkdir"))
        stack.enter_context(patch.object(Path, "read_text", read_text))
        stack.enter_context(patch.object(Path, "exists", lambda path: pid_present and path == ROOT / "data/postmaster.pid"))
        stack.enter_context(patch.object(pg.importlib.metadata, "version", return_value="synthetic-version"))
        stack.enter_context(patch.object(pg.signal, "signal"))
        stack.enter_context(patch.object(pg.subprocess, "run", return_value=SimpleNamespace(stdout=b"synthetic-thread\n")))
        stack.enter_context(patch.object(pg.subprocess, "Popen", side_effect=AssertionError("Unexpected process")))
        stack.enter_context(patch.object(pg.ctypes, "CDLL", side_effect=AssertionError("Unexpected native load")))
        stack.enter_context(patch.object(pg.socket, "socket", side_effect=AssertionError("Unexpected socket")))
        stack.enter_context(patch.object(pg.asyncio, "run", side_effect=run))
        stack.enter_context(patch.object(pg.asyncio, "wait_for", lambda coroutine, timeout: coroutine))
        stack.enter_context(patch("builtins.open", side_effect=AssertionError("Unexpected file open")))
        stack.enter_context(patch("io.open", side_effect=AssertionError("Unexpected file open")))
        stack.enter_context(redirect_stdout(io.StringIO()))
        try:
            yield SimpleNamespace(args=args, calls=calls, evidence=evidence, order=order)
        finally:
            if dict(os.environ) != before:
                raise AssertionError("Qualification changed the process environment")


class StalledBudgets(unittest.TestCase):
    def assert_dispatch(self, profile, expected):
        with qualification(profile) as capture:
            self.assertEqual(pg.qualify(capture.args), 0)
        report = capture.evidence["evidence.json"]
        actual = {call["name"]: call for call in capture.calls if call["name"].startswith("stalled-")}
        self.assertEqual({name: call["timeout"] for name, call in actual.items()}, expected)
        self.assertEqual(report["bounds"]["stalled_child_seconds"], expected)
        self.assertEqual(capture.order, ["verify", "activate"])
        self.assertEqual(len(report["cases"]), 13)
        self.assertTrue(all(report["shutdown"].values()))
        self.assertEqual([call["timeout"] for call in capture.calls if call["name"] in ("init", "start", "stop")], [15, 15, 15])
        for name, timeout in expected.items():
            with self.subTest(name=name):
                call = actual[name]
                self.assertEqual(call["directory"], ROOT)
                self.assertEqual("--managed" in call["argv"], name == "stalled-managed")
                self.assertIn("--stalled-child", call["argv"])
                self.assertIn(str(ROOT / name), call["argv"])
                case = next(case for case in report["cases"] if case["id"] == name)
                command = next(command for command in report["commands"] if command["stdout"] == name + ".stdout")
                standalone = capture.evidence[name + ".json"]
                self.assertIn("timeout_seconds", case["process"])
                self.assertEqual(case["process"]["timeout_seconds"], timeout)
                self.assertEqual(command, case["process"])
                self.assertEqual(standalone, command)

    def test_candidate_managed_five_unclosed_three_in_dispatch_and_evidence(self):
        self.assert_dispatch("pgdg16-alias", {"stalled-unclosed": 3, "stalled-managed": 5})

    def test_historical_both_three_in_dispatch_and_evidence(self):
        self.assert_dispatch("historical16.15", {"stalled-unclosed": 3, "stalled-managed": 3})

    def test_managed_failures_still_cannot_pass(self):
        for events, exit_code, timed_out, limited, expected in [
            (CANCELLED, -15, True, False, "behavior_failure"),
            (CANCELLED, -9, True, False, "behavior_failure"),
            (START, -15, True, False, "setup_failure"),
            (START, 0, False, False, "setup_failure"),
            (CLOSED, 1, False, False, "setup_failure"),
            (CLOSED, 0, False, True, "setup_failure"),
            (START + [{"event": "peer_error"}], 1, False, False, "setup_failure"),
        ]:
            with self.subTest(exit_code=exit_code, timed_out=timed_out, limited=limited, events=events):
                with qualification("pgdg16-alias", events, exit_code, timed_out, limited) as capture:
                    self.assertNotEqual(pg.qualify(capture.args), 0)
                report = capture.evidence["evidence.json"]
                case = next(case for case in report["cases"] if case["id"] == "stalled-managed")
                self.assertEqual(case["status"], expected)
                self.assertTrue(all(report["shutdown"].values()))

    def test_managed_timeout_with_complete_events_and_zero_exit_is_rejected(self):
        for profile in pg.PROFILES:
            with self.subTest(profile=profile), qualification(profile, CLOSED, 0, True) as capture:
                self.assertEqual(pg.qualify(capture.args), 2)
                report = capture.evidence["evidence.json"]
                case = next(case for case in report["cases"] if case["id"] == "stalled-managed")
                self.assertEqual(case["status"], "setup_failure")
                self.assertEqual(report["status"], "setup_failure")

    def test_managed_terminated_timeout_retains_existing_failure_classification(self):
        for profile in pg.PROFILES:
            with self.subTest(profile=profile), qualification(profile, CANCELLED, -15, True) as capture:
                self.assertEqual(pg.qualify(capture.args), 1)
                report = capture.evidence["evidence.json"]
                case = next(case for case in report["cases"] if case["id"] == "stalled-managed")
                self.assertEqual(case["status"], "behavior_failure")
                self.assertEqual(report["status"], "unexpected_observation")

    def test_process_failures_remain_setup_failures_and_stop_owned_server(self):
        for fail_at, expected_calls in [("init", ["init"]),
                                        ("stalled-managed", ["init", "start", "stalled-unclosed", "stalled-managed", "stop"])]:
            with self.subTest(fail_at=fail_at), qualification("pgdg16-alias", fail_at=fail_at) as capture:
                self.assertEqual(pg.qualify(capture.args), 2)
                report = capture.evidence["evidence.json"]
                self.assertEqual(report["status"], "setup_failure")
                self.assertEqual(report["error"], {"type": "RuntimeError", "message": "synthetic process failure"})
                self.assertEqual([call["name"] for call in capture.calls], expected_calls)
                self.assertTrue(all(report["shutdown"].values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
