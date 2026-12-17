"""Exercise live-server admission without starting PostgreSQL."""

import hashlib
import importlib.util
import io
import json
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("server_policy", ROOT / "qualify.py")
pg = importlib.util.module_from_spec(SPEC)
with patch.dict(sys.modules, {"resource": Mock(), SPEC.name: pg}):
    SPEC.loader.exec_module(pg)

BASE = ["--native-root", "unused", "--native-manifest", "unused"]
OLD = ["--profile", "historical16.15", *BASE]


class ServerPolicy(unittest.TestCase):
    def test_reviewed_server_policy_reaches_all_pinned_entry_points(self):
        manifest = (
            ROOT.parents[2] / "eval/manifests/postgresql-namespace-candidate.json"
        )
        records = json.loads(manifest.read_bytes())
        with patch.dict(sys.modules, {"resource": Mock()}):
            history = runpy.run_path(str(ROOT / "historical_tests.py"))
            self.assertEqual(
                history["SOURCE_HASHES"]["qualify.py"], records["qualifier_sha256"]
            )
            links = [
                ("namespace.py", "MANIFEST_SHA", manifest),
                (
                    "test_namespace_interruption.py",
                    "ENTRY_SHA256",
                    ROOT / "namespace.py",
                ),
                ("index_profile.py", "NAMESPACE_SHA", ROOT / "namespace.py"),
                ("prepare_index.py", "PROFILE_SHA", ROOT / "index_profile.py"),
                ("index.py", "PROFILE_SHA", ROOT / "index_profile.py"),
                ("test_index_interruption.py", "ENTRY_SHA256", ROOT / "index.py"),
            ]
            pins = [(records["qualifier_sha256"], ROOT / "qualify.py")]
            for script, key, source in links:
                pins.append((runpy.run_path(str(ROOT / script))[key], source))
        for pin, source in pins:
            with self.subTest(source=source):
                git_bytes = source.read_bytes().replace(b"\r\n", b"\n")
                self.assertEqual(hashlib.sha256(git_bytes).hexdigest(), pin)

    def test_live_routes_reject_old_server_before_setup(self):
        for mode in ("--evidence-dir", "--stalled-child"):
            with self.subTest(mode=mode), patch.object(pg, "resource") as limits:
                with patch.object(pg, "qualify"), patch.object(pg, "stalled_child"):
                    errors = io.StringIO()
                    with redirect_stderr(errors), self.assertRaises(SystemExit) as stop:
                        pg.main([*OLD, mode, "unused"])
                self.assertEqual(stop.exception.code, 2)
                self.assertIn("CVE-2026-6460", errors.getvalue())
                limits.setrlimit.assert_not_called()

    def test_preflight_still_verifies_historical_inputs(self):
        with patch.object(
            pg, "verify_profile", side_effect=ValueError("pin")
        ) as verify:
            with redirect_stderr(io.StringIO()):
                self.assertEqual(pg.main([*OLD, "--preflight-only"]), 2)
            self.assertEqual(verify.call_args.args[0].profile, "historical16.15")

    def test_patched_route_keeps_existing_qualification(self):
        args = [
            "--profile",
            "pgdg16-alias",
            *BASE,
            "--wheel-directory",
            "wheels",
            "--python-environment",
            "venv",
            "--evidence-dir",
            "lab",
        ]
        with patch.object(pg, "qualify", return_value=2) as qualify:
            self.assertEqual(pg.main(args), 2)
            self.assertEqual(qualify.call_args.args[0].profile, "pgdg16-alias")

    def test_interruption_cli_rejects_historical_profile(self):
        script = ROOT / "test_interruption.py"
        argv = [
            str(script),
            *OLD,
            "--signal",
            "SIGINT",
            "--evidence-dir",
            "unused",
            "--python-executable",
            "unused",
        ]
        errors = io.StringIO()
        with (
            patch.dict(sys.modules, {"resource": Mock()}),
            patch.object(sys, "argv", argv),
            redirect_stderr(errors),
            self.assertRaises(SystemExit) as stop,
        ):
            runpy.run_path(str(script), run_name="__main__")
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("invalid choice", errors.getvalue())
        self.assertIn("pgdg16-alias", errors.getvalue())

    def test_launch_checks_server_bytes_before_opening_logs(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(pg.subprocess, "Popen") as spawn,
        ):
            root = Path(tmp)
            (root / "postgres").write_bytes(b"unapproved server")
            for stage, tool in (("init", "initdb"), ("start", "pg_ctl")):
                command = ["prlimit", "--", str(root / tool)]
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    pg.process(command, {}, root, stage, 1)
            spawn.assert_not_called()
            self.assertEqual(list(root.iterdir()), [root / "postgres"])

    def test_launch_pin_matches_pgdg_installation_and_other_commands_skip_it(self):
        receipt = (
            ROOT.parents[2]
            / "docs/phase0/execution/postgres-local-01/installed-files.json"
        )
        expected = next(
            item["sha256"]
            for item in json.loads(receipt.read_bytes())
            if item["path"] == "usr/lib/postgresql/16/bin/postgres"
        )
        with (
            patch.object(pg, "verified_bytes") as check,
            patch.object(Path, "open", side_effect=OSError("stop")),
        ):
            with self.assertRaisesRegex(OSError, "stop"):
                pg.process(["prlimit", "--", "bin/initdb"], {}, ROOT, "init", 1)
            check.assert_called_once_with(
                Path("bin/postgres"), expected, 64 * 1024 * 1024
            )
            with self.assertRaisesRegex(OSError, "stop"):
                pg.process(["pg_ctl", "stop"], {}, ROOT, "stop", 1)
            self.assertEqual(check.call_count, 1)
