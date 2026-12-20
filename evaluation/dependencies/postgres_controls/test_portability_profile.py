"""Check the isolated interpreter projection against the reviewed WSL files."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.dependencies.postgres_controls.wsl_profile import render, stage


class PortabilityProfileTests(unittest.TestCase):
    def test_interpreter_and_dependent_pins(self):
        root = Path(__file__).resolve().parents[3]
        execution = root / "docs/phase0/execution"
        observed = json.loads(
            (execution / "postgres-portability-44/preflight.json").read_bytes()
        )
        manifest = root / "eval/manifests/postgresql-portability-45.json"
        profile = json.loads(manifest.read_bytes())
        with tempfile.TemporaryDirectory() as parent:
            lab = Path(parent) / "lab"
            stage(lab)
            original = {
                p.relative_to(lab).as_posix(): p.read_bytes()
                for p in lab.rglob("*")
                if p.is_file()
            }
        pins = {
            observed["expected_python"]: observed["observed_python"],
            "Jul 15 2026, 23:46:41": "Dec 15 2026, 18:28:39",
            "8025024": "8014048",
            "fc9dde782ca8309b65ab92e61d13318bf463cd1aa71daa8967b87b81b48b63d2": (
                "f0f00941a4e3701121e31aa2f7d185d6149da05466238e4bbcd819397c9c2084"
            ),
        }
        self.assertEqual(len(profile["files"]), 12)
        for name, rule in profile["files"].items():
            before = original.pop(name)
            expected = before
            for old, new in pins.items():
                expected = expected.replace(old.encode(), new.encode())
            self.assertNotEqual(expected, before)
            self.assertEqual(render(before, rule), expected)
            pins[rule["input"]] = hashlib.sha256(expected).hexdigest()
        self.assertEqual(len(original), 14)
        for unchanged in original.values():
            self.assertFalse(any(old.encode() in unchanged for old in pins))
        self.assertEqual(
            profile["script"]["output"],
            "2239064fa22a4faa29ab9d5af9a019dd752e10289ef7935d97475fd6d561b913",
        )

    def test_live_transfer_matches_independent_records(self):
        from evaluation.dependencies.postgres_controls.test_portability_cases import (
            sample,
        )

        root = Path(__file__).resolve().parents[3]
        run = root / "docs/phase0/execution"
        prior = json.loads(
            (run / "postgres-checkpoint-39/observations.json").read_bytes()
        )
        receipt = json.loads(
            (run / "postgres-portability-45/observations.json").read_bytes()
        )
        profile = json.loads(
            (root / "eval/manifests/postgresql-portability-45.json").read_bytes()
        )
        self.assertEqual(receipt["script_sha256"], profile["script"]["output"])
        self.assertEqual(receipt["status"], "passed")
        self.assertEqual(receipt["bounds"]["matrix_wall_seconds"], 45)
        self.assertEqual(receipt["client"], prior["client"])
        snapshot = "docs/phase0/execution/postgres-namespace-11/installed-snapshot.json"
        self.assertEqual(
            receipt["namespace"],
            dict(
                prior["namespace"], snapshot_sha256=profile["files"][snapshot]["output"]
            ),
        )
        self.assertEqual(receipt["dependency_acceptance"], "withheld")
        self.assertEqual(
            receipt["server"],
            [
                v.replace("checkpoint39", "portability45") if isinstance(v, str) else v
                for v in prior["server"]
            ],
        )
        self.assertEqual(receipt["shutdown"], prior["shutdown"])
        self.assertGreater(receipt["reaped_postmaster"], 1)
        self.assertEqual(receipt["exit_status"], 0)
        matrix = dict(receipt["matrix_result"])
        expected = dict(prior["matrix_result"])
        self.assertRegex(matrix.pop("retained_schema_prefix"), r"^rgpg_[0-9a-f]{12}_$")
        expected.pop("retained_schema_prefix")
        self.assertEqual(matrix, expected)
        self.assertEqual(len(receipt["records"]), 2)
        self.assertEqual(len(receipt["checkpoints"]), 2)
        for i, role in enumerate(("rg_alpha", "rg_bravo")):
            checkpoint = receipt["checkpoints"][i]
            self.assertGreater(checkpoint["reader_pid"], 1)
            self.assertGreater(checkpoint["writer_pid"], 1)
            self.assertNotEqual(checkpoint["writer_pid"], checkpoint["reader_pid"])
            self.assertEqual(checkpoint["role"], role)
            self.assertEqual(checkpoint["counts"], [1, 1, 1])
            self.assertEqual(checkpoint["foreign_counts"], [0, 0, 0])
            self.assertEqual(checkpoint["checkpoint_id"], "001")
            expected_record = sample(role, (21, 42)[i])
            raw = json.dumps(
                expected_record, sort_keys=True, separators=(",", ":")
            ).encode()
            self.assertEqual(
                receipt["records"][i],
                {
                    "record": expected_record,
                    "remaining": (72, 51)[i],
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                },
            )
