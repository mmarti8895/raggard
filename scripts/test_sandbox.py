import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("sandbox.py")


class SandboxTest(unittest.TestCase):
    def test_workspace_register_requires_the_declared_row(self):
        checker = runpy.run_path(str(SCRIPT.with_name("verify_planning.py")))
        check = checker["check_workspace"]
        source = "docs/requirements/context-workspace/PRD.md"
        record = {
            "id": "CW-01",
            "priority": "P1",
            "requirement": "Review sources",
            "source": source,
            "source_line": 2,
        }
        row = "| CW-01 | P1 | Review sources |"
        self.assertEqual(check([record], ["heading", row]), [])
        for lines in (
            [],
            [row],
            ["heading", row, row],
            ["heading", row.replace("P1", "??")],
        ):
            self.assertTrue(check([record], lines))
        self.assertTrue(check([], ["heading", row]))
        self.assertTrue(check([dict(record, source="PRD.md")], ["heading", row]))

    def launcher(self, filename):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / filename
        path.touch()
        empty = path.parent / "empty"
        empty.mkdir()
        search = patch(
            "os.get_exec_path",
            return_value=[".", str(SCRIPT.parent), str(empty), temp.name],
        )
        search.start()
        self.addCleanup(search.stop)
        return str(path)

    def test_native_launcher_denial_never_retries(self):
        native = self.launcher("codex.exe")
        Path(native).with_suffix(".cmd").touch()
        with patch(
            "subprocess.run", return_value=subprocess.CompletedProcess([], 9)
        ) as run:
            self.assertEqual(runpy.run_path(str(SCRIPT))["main"](), 9)
            run.assert_called_once()
            command = run.call_args.args[0]
            self.assertEqual(
                command,
                [
                    native,
                    "sandbox",
                    "-c",
                    "sandbox_mode=read-only",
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
            self.assertFalse(run.call_args.kwargs["cwd"].exists())

    def test_reject_repository_launcher_even_on_path(self):
        native = Path(self.launcher("codex.exe"))
        resolve = runpy.run_path(str(SCRIPT))["sandbox_command"]
        with (
            patch.dict(resolve.__globals__, ROOT=native.parent.resolve()),
            self.assertRaisesRegex(FileNotFoundError, "Codex"),
        ):
            resolve()

    def test_missing_launcher_fails_before_start(self):
        with (
            patch("os.get_exec_path", return_value=[".", str(SCRIPT.parent)]),
            patch("subprocess.run") as run,
        ):
            with self.assertRaisesRegex(FileNotFoundError, "Codex"):
                runpy.run_path(str(SCRIPT))["main"]()
            run.assert_not_called()

    def test_read_only_check_and_cleanup(self):
        legacy = self.launcher("codex.cmd")

        def check(command, *, check, cwd, timeout):
            self.assertEqual(
                command[:5],
                [legacy, "sandbox", "windows", "-c", "sandbox_mode=read-only"],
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
            workspace = cwd / "docs/requirements/context-workspace/PRD.md"
            self.assertIn(b"| CW-08 |", workspace.read_bytes())
            self.assertFalse((cwd / ".git").exists())
            return subprocess.CompletedProcess(command, 17)

        with patch("subprocess.run", side_effect=check) as run:
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(str(SCRIPT), run_name="__main__")
            self.assertEqual(result.exception.code, 17)
            self.assertFalse(run.call_args.kwargs["cwd"].exists())

    def test_timeout_never_falls_back(self):
        self.launcher("codex.cmd")
        with patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired("codex", 60)
        ) as run:
            main = runpy.run_path(str(SCRIPT))["main"]
            with self.assertRaises(subprocess.TimeoutExpired):
                main()
            run.assert_called_once()
            self.assertFalse(run.call_args.kwargs["cwd"].exists())
