"""Stdlib boundary captures; no selected packages, native code or server execution."""

from contextlib import ExitStack, contextmanager, redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import shlex
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch


spec = importlib.util.spec_from_file_location("credential_qualification", Path(__file__).with_name("qualify.py"))
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)

PASSWORD = "raggard-synthetic-only"
ROOT = Path("/tmp/raggard-resume-05/pg-lab/credentials18-capture")


class Captured(BaseException):
    """Stop at the external consumption boundary, before any real connection."""


@contextmanager
def boundaries(profile="historical16.15", reject=False):
    events = []
    pid_present = False
    inputs = pg.ProfileInputs(profile, Path("/synthetic/native"), Path("/synthetic/manifest"))
    verified = pg.VerifiedProfile(inputs, {"synthetic": True})
    args = SimpleNamespace(profile=profile, native_root=inputs.native_root,
                           native_manifest=inputs.native_manifest, evidence_dir=ROOT)
    make_conninfo = Mock(return_value="captured-conninfo-token")
    connect = Mock(side_effect=Captured)
    pool = Mock(side_effect=Captured)
    psycopg = ModuleType("psycopg")
    psycopg.connect = connect
    psycopg.pq = SimpleNamespace(version=lambda: 160015, __impl__="synthetic")
    conninfo = ModuleType("psycopg.conninfo")
    conninfo.make_conninfo = make_conninfo
    psycopg.conninfo = conninfo
    psycopg_pool = ModuleType("psycopg_pool")
    psycopg_pool.AsyncConnectionPool = pool

    def verify(actual):
        events.append("verify")
        if actual != inputs:
            raise AssertionError("Profile inputs changed")
        if reject:
            raise ValueError("synthetic rejected proof")
        return verified

    def activate(actual):
        if actual is not verified:
            raise AssertionError("Activation did not consume verified proof")
        events.append("activate")

    def process(argv, env, directory, label, timeout):
        nonlocal pid_present
        events.append(label)
        if label == "start":
            pid_present = True
        elif label == "stop":
            pid_present = False
        return {"exit_code": 0, "timed_out": False, "output_limited": False}

    def read_text(path, *args, **kwargs):
        if path == Path("/proc/self/maps"):
            return ""
        if path == ROOT / "data/postmaster.pid":
            return f"424242\n{ROOT / 'data'}\n"
        raise AssertionError(f"Unexpected file read: {path}")

    def run_until_capture(coroutine):
        try:
            return coroutine.send(None)
        finally:
            coroutine.close()

    before = dict(os.environ)
    with ExitStack() as stack:
        stack.enter_context(patch.dict(sys.modules, {"psycopg": psycopg,
                                                   "psycopg.conninfo": conninfo,
                                                   "psycopg_pool": psycopg_pool}))
        for name, value in {"verify_profile": verify, "activate_profile": activate,
                            "native_environment": lambda proof: {"PATH": "/synthetic/bin"},
                            "check_client_identity": Mock(), "digest": lambda path: "synthetic-hash",
                            "write_json": Mock(), "process": process}.items():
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
        listener_factory = stack.enter_context(patch.object(pg.socket, "socket"))
        thread_factory = stack.enter_context(patch.object(pg.threading, "Thread"))
        stack.enter_context(patch.object(pg.asyncio, "run", side_effect=run_until_capture))
        stack.enter_context(patch("builtins.open", side_effect=AssertionError("Unexpected file open")))
        stack.enter_context(patch("io.open", side_effect=AssertionError("Unexpected file open")))
        stack.enter_context(redirect_stdout(io.StringIO()))
        try:
            yield SimpleNamespace(args=args, inputs=inputs, events=events,
                                  make_conninfo=make_conninfo, connect=connect, pool=pool,
                                  listener=listener_factory, thread=thread_factory)
        finally:
            if dict(os.environ) != before:
                raise AssertionError("Qualification changed the process environment")


class CredentialBoundaries(unittest.TestCase):
    def test_normal_conninfo_and_connect_receive_explicit_synthetic_password(self):
        for profile in pg.PROFILES:
            with self.subTest(profile=profile), boundaries(profile) as capture:
                with self.assertRaises(Captured):
                    pg.qualify(capture.args)
                capture.make_conninfo.assert_called_once_with(
                    host=str(ROOT / "socket"), port=55433, dbname="postgres", user="raggard_eval",
                    connect_timeout=3, application_name="raggard_pg05_synthetic", password=PASSWORD)
                capture.connect.assert_called_once_with("captured-conninfo-token", autocommit=True)
                self.assertEqual(capture.events, ["verify", "activate", "init", "start", "stop"])
                capture.listener.assert_not_called()

    def check_stalled(self, managed):
        for profile in pg.PROFILES:
            with self.subTest(profile=profile), boundaries(profile) as capture:
                with self.assertRaises(Captured):
                    pg.stalled_child(ROOT / "stalled", managed, capture.inputs)
                capture.pool.assert_called_once()
                args, kwargs = capture.pool.call_args
                self.assertEqual(len(args), 1)
                fields = [part.split("=", 1) for part in shlex.split(args[0])]
                self.assertEqual(len(fields), len(dict(fields)), "Duplicate DSN parameter")
                self.assertEqual(dict(fields), {"host": str(ROOT / "stalled"), "port": "55434",
                                              "dbname": "synthetic", "user": "synthetic",
                                              "connect_timeout": "10", "password": PASSWORD})
                self.assertEqual(kwargs, {"open": False, "min_size": 1, "max_size": 1,
                                          "num_workers": 1, "reconnect_timeout": 1,
                                          "name": "rgpg05-stalled"})
                self.assertEqual(capture.events, ["verify", "activate"])
                capture.connect.assert_not_called()
                capture.listener.return_value.close.assert_called_once_with()
                capture.thread.return_value.join.assert_called_once_with(timeout=1)

    def test_stalled_managed_constructor_has_explicit_synthetic_password(self):
        self.check_stalled(True)

    def test_stalled_unclosed_constructor_has_explicit_synthetic_password(self):
        self.check_stalled(False)

    def test_failed_normal_proof_prevents_activation_and_connection(self):
        for profile in pg.PROFILES:
            with self.subTest(profile=profile), boundaries(profile, reject=True) as capture:
                if profile == "pgdg16-alias":
                    with self.assertRaisesRegex(ValueError, "synthetic rejected proof"):
                        pg.qualify(capture.args)
                else:
                    self.assertEqual(pg.qualify(capture.args), 2)
                self.assertEqual(capture.events, ["verify"])
                capture.make_conninfo.assert_not_called()
                capture.connect.assert_not_called()
                capture.pool.assert_not_called()
                capture.listener.assert_not_called()

    def test_failed_stalled_proof_prevents_activation_listener_and_pool(self):
        for profile in pg.PROFILES:
            for managed in (False, True):
                with self.subTest(profile=profile, managed=managed), boundaries(profile, reject=True) as capture:
                    with self.assertRaisesRegex(ValueError, "synthetic rejected proof"):
                        pg.stalled_child(ROOT / "stalled", managed, capture.inputs)
                    self.assertEqual(capture.events, ["verify"])
                    capture.connect.assert_not_called()
                    capture.pool.assert_not_called()
                    capture.listener.assert_not_called()
                    capture.thread.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
