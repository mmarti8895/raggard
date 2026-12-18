import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.dependencies.postgres_controls.wsl_profile import render, stage


class WslProfileTests(unittest.TestCase):
    def test_stage_creates_only_a_fresh_projection(self):
        with tempfile.TemporaryDirectory() as parent:
            dest = Path(parent) / "profile"
            stage(dest)
            self.assertEqual(sum(p.is_file() for p in dest.rglob("*")), 26)
            with self.assertRaises(FileExistsError):
                stage(dest)

    def test_untrusted_manifest_cannot_select_files(self):
        with tempfile.TemporaryDirectory() as parent:
            source = Path(parent)
            manifest = source / "eval/manifests/postgresql-wsl.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "manifest"):
                stage(source / "projection", source)
            self.assertFalse((source / "projection").exists())

    def test_only_verified_bytes_are_transformed(self):
        before, after = b"old old", b"new new"
        rule = {
            "input": hashlib.sha256(before).hexdigest(),
            "replace": {"old": "new"},
            "output": hashlib.sha256(after).hexdigest(),
        }
        self.assertEqual(render(before, rule), after)
        with self.assertRaisesRegex(ValueError, "input"):
            render(before + b"!", rule)
        with self.assertRaisesRegex(ValueError, "output"):
            render(before, dict(rule, replace={"old": "other"}))

    def test_wsl_chain_preserves_fixtures_and_native_packages(self):
        root = Path(__file__).resolve().parents[3]
        base = root / "eval/manifests"
        profile = json.loads((base / "postgresql-wsl.json").read_bytes())
        outputs = {}
        for name, rule in profile["files"].items():
            raw = (root / name).read_bytes().replace(b"\r\n", b"\n")
            outputs[name] = render(raw, rule)
        alias = "eval/manifests/postgresql-pgdg16-alias.json"
        native = json.loads((root / alias).read_bytes())
        current = json.loads(outputs[alias])
        native["python"].pop("environment_snapshot")
        current["python"].pop("environment_snapshot")
        self.assertEqual(native, current)
        for name, raw in outputs.items():
            if "test_postgres_" in name:
                self.assertEqual(
                    raw, (root / name).read_bytes().replace(b"\r\n", b"\n")
                )
        index = json.loads(outputs["eval/manifests/postgresql-index-candidate.json"])
        self.assertEqual(index["owner"], {"uid": 999, "gid": 989})
        self.assertEqual(
            index["base_manifest"]["sha256"], hashlib.sha256(outputs[alias]).hexdigest()
        )
