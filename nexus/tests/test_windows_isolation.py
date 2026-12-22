"""Behavioral checks for the Stage 1B offline boundary."""

import json
import os
import runpy
import subprocess
import tempfile
import unittest
from math import nan
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock, patch

GATE = runpy.run_path(str(Path(__file__).with_name("windows_isolation.py")))
allowed = GATE["allowed"]
check_inventory = GATE["check_inventory"]

RUN = "20f1ba3757ce425d824cb07897784830"
DIGEST = "1" * 64
SHELL = "95CE2ACBC6CD9D7F4A22759D39A8D40FC2A53CEEECF068EF856849F0D2076961"


def report(**changes):
    fields = {
        "run": RUN,
        "digest": DIGEST,
        "shell": SHELL,
        "login": "WDAGUtilityAccount",
        "build": "26100",
        "admin": True,
        "readOnly": True,
        "inputs": 1,
        "external": 0,
        "routes": 0,
        "occupied": 0,
        "home": False,
        "bfe": "Running",
        "firewall": "Running",
        "wfp": True,
        "baseline": "8/0/0/1/1",
    }
    fields.update(changes)
    return json.dumps(fields).encode()


class InventoryTests(unittest.TestCase):
    def test_reject_wrong_guest_or_control(self):
        check_inventory(report(), RUN, DIGEST, 0)
        for key, value in json.loads(report()).items():
            with self.subTest(field=key), self.assertRaises(ValueError):
                check_inventory(report(**{key: None}), RUN, DIGEST, 1)
            with self.subTest(type=key), self.assertRaises(ValueError):
                check_inventory(report(**{key: str(value) + "x"}), RUN, DIGEST, 1)
        for wrong in (
            report(admin=1),
            report(occupied=False),
            report(unknown=True),
            report(external=1),
            report(login="SYSTEM"),
            report(digest="0" * 64),
        ):
            with self.assertRaises(ValueError):
                check_inventory(wrong, RUN, DIGEST, 1)

    def test_untrusted_reports(self):
        pairs = list(json.loads(report()).items())
        for raw in (
            json.dumps(pairs).encode(),
            report().replace(b'"admin": true', b'"baseline":"8/0/0/1/1"'),
            b"null",
            b"{}",
            b"[]",
            b"\xff",
            b" " * 2048 + report(),
            report()[:-1] + b',"admin": true}',
            report()[:-1] + b',"admin": false}',
        ):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                check_inventory(raw, RUN, DIGEST, 1)
        for run, digest in (("", DIGEST), (RUN, "bad")):
            with self.assertRaises(ValueError):
                check_inventory(report(run=run, digest=digest), run, digest, 0)

    def test_policy_record(self):
        self.assertEqual(
            check_inventory(report(baseline="7/2/3/0/1"), RUN, DIGEST, 1),
            {"layers": 7, "hard": 2, "redirects": 3, "primary": False, "quota": True},
        )
        for bad in ("8/0/0/1/2", "invalid", None, 1):
            with self.assertRaises(ValueError):
                check_inventory(report(baseline=bad), RUN, DIGEST, 1)

    def test_expired(self):
        for elapsed in (20, 21, -1, nan):
            with self.subTest(elapsed=elapsed), self.assertRaises(ValueError):
                check_inventory(report(), RUN, DIGEST, elapsed)


class OutputTests(unittest.TestCase):
    def test_private_report(self):
        read = GATE["read_report"]
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            path = root / "inventory.json"
            path.write_bytes(report())
            self.assertEqual(read(root), report())
            alias = root / "alias"
            os.link(path, alias)
            with self.assertRaises(ValueError):
                read(root)
            alias.unlink()
            path.write_bytes(b"*" * 2049)
            with self.assertRaises(ValueError):
                read(root)
            path.unlink()
            path.mkdir()
            with self.assertRaises(ValueError):
                read(root)

    def test_metadata(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            path = root / "inventory.json"
            path.write_bytes(report())
            with (
                patch.object(
                    Path, "lstat", return_value=SimpleNamespace(st_file_attributes=1024)
                ),
                self.assertRaises(ValueError),
            ):
                GATE["read_report"](root)
            with (
                patch.object(
                    Path,
                    "lstat",
                    return_value=SimpleNamespace(
                        st_file_attributes=0, st_mode=33188, st_nlink=2
                    ),
                ),
                self.assertRaises(ValueError),
            ):
                GATE["read_report"](root)

    def test_all_clocks(self):
        for stage, limit in (("startup", 20), ("request", 10), ("cleanup", 5)):
            GATE["check_phase"](stage, limit - 0.1)
            for late in (limit, limit + 1, -1, nan):
                with (
                    self.subTest(stage=stage, late=late),
                    self.assertRaises(ValueError),
                ):
                    GATE["check_phase"](stage, late)


class NativePolicyTests(unittest.TestCase):
    def test_native_baseline(self):
        check = GATE["check_baseline"]
        baseline = {
            "layers": 8,
            "hard": 0,
            "redirects": 0,
            "primary": True,
            "quota": True,
        }
        check(baseline)
        for key, value in (
            ("layers", 7),
            ("hard", 1),
            ("redirects", 2),
            ("primary", False),
            ("quota", False),
            ("hard", False),
            ("extra", True),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                check({**baseline, key: value})


class PolicyTests(unittest.TestCase):
    def test_endpoint_exceptions(self):
        for action in ("assign", "listen", "accept", "connect"):
            role = "client" if action == "connect" else "server"
            app = role + ".exe"
            self.assertTrue(allowed(role, app, action, "127.0.0.1", 18181, "tcp4"))
            bad_fields: list[list[Any]] = [
                [
                    "client" if role == "server" else "server",
                    "mcp",
                    "git",
                    "controller",
                    "other",
                ],
                ["other.exe", "python.exe"],
                ["raw"],
                ["0.0.0.0", "127.0.0.2", "::1", "::ffff:127.0.0.1", "192.0.2.1"],
                [0, 18182, 18181.0],
                ["udp4", "tcp6", "raw"],
            ]
            for field, invalid in enumerate(bad_fields):
                for value in invalid:
                    case = [role, app, action, "127.0.0.1", 18181, "tcp4"]
                    case[field] = value
                    with self.subTest(case=case):
                        self.assertFalse(allowed(*case))


class WatchdogTests(unittest.TestCase):
    owner = "a5ab8325-3ef3-47e1-a61a-a00fba4598e0"

    def test_desktop_never_waits_for_inherited_handles(self):
        with patch("subprocess.run") as run:
            GATE["desktop"]("wsb.exe", self.owner, 6)
        run.assert_called_once_with(
            ["wsb.exe", "connect", "--id", self.owner, "--raw"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=6,
            check=True,
            creationflags=0x08000000,
        )

    def test_reject_noncanonical_id_or_deadline(self):
        with patch("subprocess.run") as run:
            for key, deadline in (
                ("", 1),
                ("not-an-id", 1),
                (self.owner, 0),
                (self.owner, 21),
            ):
                with self.assertRaises(ValueError):
                    GATE["desktop"]("wsb.exe", key, deadline)
            run.assert_not_called()

    def test_disarm_only_after_shutdown(self):
        action = Mock(return_value=3)
        with patch("threading.Timer") as timer, patch("subprocess.run") as run:
            self.assertEqual(
                GATE["guarded_inventory"]("wsb.exe", self.owner, 12, action), 3
            )
            timer.return_value.start.assert_called_once()
            timer.return_value.cancel.assert_called_once()
            timer.return_value.join.assert_called_once_with(5)
            run.assert_called_once_with(
                ["wsb.exe", "stop", "--id", self.owner, "--raw"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=4,
                creationflags=0x08000000,
            )

    def test_independent_stop_while_action_blocked(self):
        with patch("threading.Timer") as timer, patch("subprocess.run") as run:

            def overrun():
                timer.call_args.args[1]()
                run.assert_called_once()
                raise TimeoutError

            with self.assertRaises(TimeoutError):
                GATE["guarded_inventory"]("wsb.exe", self.owner, 6, overrun)
            self.assertEqual(timer.call_args.args[0], 6)
            run.assert_called_once()
            timer.return_value.join.assert_called_once_with(5)

    def test_failed_disposal_is_not_success(self):
        with (
            patch("threading.Timer") as timer,
            patch("subprocess.run", side_effect=TimeoutError),
        ):
            action = Mock(return_value=True)
            with self.assertRaises(TimeoutError):
                GATE["guarded_inventory"]("wsb.exe", self.owner, 10, action)
            timer.return_value.cancel.assert_called_once()
            timer.return_value.join.assert_called_once_with(5)

    def test_expiry_cannot_accept_late_report(self):
        with patch("threading.Timer") as timer, patch("subprocess.run"):

            def expired():
                timer.call_args.args[1]()
                return "late"

            with self.assertRaises(TimeoutError):
                GATE["guarded_inventory"]("wsb.exe", self.owner, 10, expired)

    def test_invalid_watchdog_cannot_start(self):
        with patch("threading.Timer") as timer, patch("subprocess.run") as run:
            action = Mock()
            with self.assertRaises(ValueError):
                GATE["guarded_inventory"]("wsb.exe", "", 10, action)
            timer.assert_not_called()
            run.assert_not_called()
            action.assert_not_called()
