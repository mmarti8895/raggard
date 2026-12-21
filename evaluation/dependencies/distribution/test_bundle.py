import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import bundle


class Candidate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name) / "bundle"

    def test_offline_inventory(self):
        with patch.object(sys, "argv", ["bundle.py", str(self.stage)]):
            runpy.run_path(str(bundle.HERE / "bundle.py"), run_name="__main__")
        receipt = json.loads((self.stage / "inventory.json").read_bytes())
        self.assertEqual(
            set(receipt["files"]),
            {
                p.relative_to(self.stage).as_posix()
                for p in self.stage.rglob("*")
                if p.is_file() and p.name != "inventory.json"
            },
        )
        for name, digest in receipt["files"].items():
            self.assertEqual(
                digest, sha256((self.stage / name).read_bytes()).hexdigest()
            )
        self.assertEqual(
            receipt,
            json.loads((bundle.REGISTRY.parent / "inventory.json").read_bytes()),
        )
        self.assertEqual(len(receipt["files"]), 18)
        self.assertEqual(
            receipt["wheel_candidates"],
            [
                row
                for row in (bundle.HERE.parent / "postgres.lock")
                .read_text()
                .splitlines()
                if row and not row.startswith("#")
            ],
        )
        self.assertFalse((self.stage / "nexus" / "agents").exists())
        self.assertFalse((self.stage / "pg-password").exists())
        with self.assertRaises(FileExistsError):
            bundle.stage(self.stage)

    def test_only_local_ui_and_isolated_checks(self):
        bundle.stage(self.stage)
        services = json.loads((self.stage / "compose.json").read_bytes())["services"]
        self.assertEqual(set(services), {"nexus", "postgres", "contracts"})
        self.assertEqual(services["nexus"]["ports"], ["127.0.0.1:8766:8766"])
        for name, service in services.items():
            self.assertEqual(service["platform"], "linux/amd64")
            self.assertRegex(service["image"], r"@sha256:[0-9a-f]{64}$")
            self.assertEqual(service["pull_policy"], "never")
            self.assertTrue(service["read_only"])
            self.assertEqual(service["cap_drop"], ["ALL"])
            self.assertIn(service["user"], ["1000:1000", "999:999"])
            for mount in service.get("volumes", []):
                self.assertTrue(mount["read_only"])
                self.assertFalse(mount["bind"]["create_host_path"])
            if name != "nexus":
                self.assertEqual(service["network_mode"], "none")
                self.assertNotIn("ports", service)
                self.assertTrue(service["profiles"])
        self.assertIn("listen_addresses=", services["postgres"]["command"])
        self.assertNotIn("POSTGRES_PASSWORD", services["postgres"]["environment"])

    def test_changed_registry_bytes_or_floating_reference_cannot_stage(self):
        with patch.object(bundle, "REGISTRY", self.stage.parent):
            (self.stage.parent / "node.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "node.json"):
                bundle.stage(self.stage)
        raw = bundle.COMPOSE.read_text()
        floating = self.stage.parent / "mutable.json"
        floating.write_text(raw.replace("@sha256:", ":"))
        with (
            patch.object(bundle, "COMPOSE", floating),
            self.assertRaisesRegex(ValueError, "pin"),
        ):
            bundle.stage(self.stage)
        self.assertFalse(self.stage.exists())

    def test_schema_job_ignores_ambient_modules_and_detects_schema_drift(self):
        bundle.stage(self.stage)
        services = json.loads((self.stage / "compose.json").read_bytes())["services"]
        command = services["contracts"]["command"]
        self.assertEqual(command[0], "python")
        cwd = self.stage / "contracts"
        marker = self.stage / "loaded"
        shadow = self.stage / "raggard"
        shadow.mkdir()
        (shadow / "__init__.py").write_text("raise RuntimeError('shadow import')\n")
        (self.stage / "sitecustomize.py").write_text(
            "from pathlib import Path\nPath('../loaded').touch()\n"
        )

        def check():
            return subprocess.run(
                [sys.executable, *command[1:]],
                cwd=cwd,
                check=False,
                env={**os.environ, "PYTHONPATH": str(self.stage)},
                capture_output=True,
                timeout=10,
            )

        result = check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())
        self.assertIn("-S", command)
        (cwd / "docs/contracts/local-query.schema.json").write_bytes(b"{}")
        result = check()
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"local-query.schema.json differs", result.stderr)

    def test_rejects_changes_to_runtime_controls_before_writing(self):
        original = bundle.COMPOSE.read_text()
        changed = self.stage.parent / "changed.json"
        for old, new in (
            ('"none"', '"host"'),
            ('"1000:1000"', '"0:0"'),
            ('"read_only": true', '"read_only": false'),
            ('"never"', '"always"'),
            ("library/python@", "other/python@"),
        ):
            changed.write_text(original.replace(old, new))
            with (
                self.subTest(old=old),
                patch.object(bundle, "COMPOSE", changed),
                self.assertRaisesRegex(ValueError, "review"),
            ):
                bundle.stage(self.stage)
            self.assertFalse(self.stage.exists())

    def test_wrong_platform_never_stages(self):
        with (
            patch.object(
                bundle,
                "verified",
                side_effect=[
                    {"config": {"digest": "sha256:fixture"}},
                    {"os": "linux", "architecture": "arm64"},
                ],
            ),
            self.assertRaisesRegex(ValueError, "platform"),
        ):
            bundle.stage(self.stage)
        self.assertFalse(self.stage.exists())

    def test_compose_cannot_extend_reviewed_footprint(self):
        config = json.loads(bundle.COMPOSE.read_bytes())
        services = config["services"]
        modified = self.stage.parent / "changed.json"
        for change in (
            {"extra": services["nexus"]},
            {"nexus": services["nexus"] | {"platform": "linux/arm64"}},
        ):
            modified.write_text(json.dumps(config | {"services": services | change}))
            with (
                self.subTest(change=list(change)),
                patch.object(bundle, "COMPOSE", modified),
                self.assertRaisesRegex(ValueError, "review"),
            ):
                bundle.stage(self.stage)
            self.assertFalse(self.stage.exists())
