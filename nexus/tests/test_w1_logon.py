"""A desktop response must not trigger inventory until the marker arrives."""

import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock

GATE = runpy.run_path(str(Path(__file__).with_name("w1_logon.py")))
MARK = (2, 17, 1234)


class LogonTests(unittest.TestCase):
    def test_interactive_create_new_only(self):
        token = "a5" * 16
        cmd = GATE["logon_command"](token)
        self.assertIn(r"C:\RgOut\ready-" + token, cmd)
        self.assertIn("CreateNew", cmd)
        self.assertIn("WindowsIdentity", cmd)
        self.assertIn("WDAGUtilityAccount", cmd)
        self.assertIn("IsSystem", cmd)
        self.assertIn("SessionId", cmd)
        self.assertNotIn("inventory.json", cmd)
        for bad in ("", "A" * 32, token + "\n", token[:-1] + "'", "../" + token):
            with self.assertRaises(ValueError):
                GATE["logon_command"](bad)

    def setUp(self):
        self.now = 2.0
        self.observe = Mock(return_value=None)
        self.dispatch = Mock()
        self.waits = []

    def advance(self, duration):
        self.waits.append(duration)
        self.now += duration

    def schedule(self):
        return GATE["schedule"](
            0.0, self.observe, self.dispatch, lambda: self.now, self.advance
        )

    def test_no_session_then_single_dispatch(self):
        self.observe.side_effect = [None, None, MARK]

        def existing_login(budget):
            if len(self.waits) != 2:
                raise OSError(1312, "No existing logon session")
            self.advance(budget - 1)

        with self.assertRaisesRegex(OSError, "No existing logon session"):
            existing_login(10)
        self.dispatch.side_effect = existing_login
        self.assertEqual(self.schedule(), MARK)
        self.dispatch.assert_called_once_with(10)

    def test_late_marker_shares_startup_clock(self):
        self.now = 19.75
        self.observe.return_value = MARK
        self.assertEqual(self.schedule(), MARK)
        self.dispatch.assert_called_once_with(0.25)

    def test_missing_marker_does_not_dispatch(self):
        self.now = 19.99
        with self.assertRaises(TimeoutError):
            self.schedule()
        self.dispatch.assert_not_called()
        self.assertEqual(self.now, 20)

    def test_clock_expired_while_observing(self):
        def delayed():
            self.now = 20
            return MARK

        self.observe.side_effect = delayed
        with self.assertRaises(TimeoutError):
            self.schedule()
        self.dispatch.assert_not_called()

    def test_no_retries_on_failure(self):
        self.observe.return_value = MARK
        self.dispatch.side_effect = OSError(1312, "Missing logon session")
        with self.assertRaises(OSError):
            self.schedule()
        self.dispatch.assert_called_once()

    def test_late_command_rejected(self):
        self.observe.return_value = MARK
        self.dispatch.side_effect = self.advance
        with self.assertRaises(TimeoutError):
            self.schedule()
        self.dispatch.assert_called_once()

    def test_invalid_marker_never_dispatches(self):
        self.observe.side_effect = ValueError("unexpected file")
        with self.assertRaises(ValueError):
            self.schedule()
        self.dispatch.assert_not_called()

    def test_replaced_marker_invalidates_report(self):
        GATE["confirm"](MARK, MARK)
        for changed in (None, (2, 18, 1234), (2, 17, 1250)):
            with self.assertRaises(ValueError):
                GATE["confirm"](MARK, changed)
