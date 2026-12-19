import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("sandbox.py")


class SandboxTest(unittest.TestCase):
    def test_read_only_check_and_cleanup(self):
        def check(command, *, check, cwd, timeout):
            self.assertEqual(
                command[:5],
                ["codex.cmd", "sandbox", "windows", "-c", "sandbox_mode=read-only"],
            )
            self.assertEqual(
                command[5:],
                [
                    "--",
                    sys.executable,
                    "-I",
                    "-B",
                    "-X",
                    "utf8",
                    "scripts/verify_planning.py",
                    "--self-test",
                ],
            )
            self.assertFalse(check)
            self.assertEqual(timeout, 60)
            self.assertNotIn(b"\r\n", (cwd / "PRD.md").read_bytes())
            self.assertFalse((cwd / ".git").exists())
            return subprocess.CompletedProcess(command, 17)

        with patch("subprocess.run", side_effect=check) as run:
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(str(SCRIPT), run_name="__main__")
            self.assertEqual(result.exception.code, 17)
            self.assertFalse(run.call_args.kwargs["cwd"].exists())

    def test_timeout_never_falls_back(self):
        with patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired("codex", 60)
        ) as run:
            main = runpy.run_path(str(SCRIPT))["main"]
            with self.assertRaises(subprocess.TimeoutExpired):
                main()
            run.assert_called_once()
            self.assertFalse(run.call_args.kwargs["cwd"].exists())
