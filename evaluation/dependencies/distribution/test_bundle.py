import json
import os
import runpy
import shutil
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

    def test_build_only_contracts(self):
        with patch.object(
            sys, "argv", ["bundle.py", "--build-only-contracts", str(self.stage)]
        ):
            runpy.run_path(str(bundle.HERE / "bundle.py"), run_name="__main__")
        expected = json.loads(bundle.COMPOSE.read_bytes())
        held = expected["services"].pop("contracts")
        self.assertEqual(
            json.loads((self.stage / "compose.json").read_bytes()), expected
        )
        receipt = json.loads((self.stage / "inventory.json").read_bytes())
        self.assertEqual(set(receipt["images"]), {"nexus", "postgres"})
        self.assertNotIn(held["image"], json.dumps(receipt))
        self.assertFalse((self.stage / "contracts").exists())
        self.assertEqual(len(receipt["files"]), 13)
        self.assertEqual(
            receipt["files"],
            {
                f.relative_to(self.stage).as_posix(): sha256(f.read_bytes()).hexdigest()
                for f in self.stage.rglob("*")
                if f.is_file() and f.name != "inventory.json"
            },
        )

    def test_build_only_checks_inputs_before_execution_or_delivery(self):
        with (
            patch.object(bundle, "REVIEWED_INPUTS", "0" * 64),
            patch.object(subprocess, "run") as run,
            self.assertRaisesRegex(ValueError, "schema inputs"),
        ):
            bundle.stage(self.stage, build_only_contracts=True)
        run.assert_not_called()
        self.assertFalse(self.stage.exists())
        with (
            patch.object(
                subprocess,
                "run",
                side_effect=subprocess.CalledProcessError(1, "python"),
            ) as run,
            self.assertRaises(subprocess.CalledProcessError),
        ):
            bundle.stage(self.stage, build_only_contracts=True)
        self.assertEqual(run.call_args.args[0][1:4], ["-E", "-S", "-B"])
        self.assertFalse(self.stage.exists())
        self.assertFalse(run.call_args.kwargs["cwd"].exists())

    def test_changed_lock_or_contract_cannot_enter_build_only_variant(self):
        lock = self.stage.parent / "postgres.lock"
        original = (bundle.HERE.parent / lock.name).read_bytes()
        lock.write_bytes(original.replace(b"annotated-doc==0.", b"annotated-doc==1."))
        root = self.stage.parent / "checkout"
        for name in ("src/raggard/contracts", "docs/contracts"):
            shutil.copytree(bundle.ROOT / name, root / name)
        (root / "nexus").mkdir()
        for asset in bundle.ASSETS:
            shutil.copyfile(bundle.ROOT / "nexus" / asset, root / "nexus" / asset)
        for change in ("lock", "schema"):
            with (
                self.subTest(change=change),
                patch.object(bundle, "HERE", lock.parent / "distribution"),
                patch.object(bundle, "ROOT", root),
                patch.object(subprocess, "run") as run,
            ):
                with self.assertRaises(ValueError):
                    bundle.stage(self.stage, build_only_contracts=True)
                run.assert_not_called()
                self.assertFalse(self.stage.exists())
            lock.write_bytes(original)
            (root / "docs/contracts/local-query.schema.json").write_bytes(b"{}")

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
