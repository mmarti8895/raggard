"""Offline consistency checks for the measured development hosts."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "docs/phase0/execution"


class HostInventoryTests(unittest.TestCase):
    def setUp(self):
        self.raw = (HISTORY / "assets-49b/host.json").read_text(encoding="utf8")
        self.host = json.loads(self.raw)

    def test_windows_release_pair(self):
        node = self.host["node"]
        self.assertEqual(node["versions"]["node"], "24.14.0")
        self.assertEqual(node["platform"], ["win32", "x64"])
        self.assertEqual(
            node["binary"],
            "63c259c81e5d472b5f11c8d506070130cb04a1ecf84b80377a34ed6ec9048088",
        )
        self.assertEqual(
            node["source"],
            "9fe025ef4028aba95d16e7810518bf4a5e8abfb0bdc07d8a3fdbb0afd538d77f",
        )
        self.assertEqual(
            node["license"],
            "4573185d56580da2b890ba34a85a409257640f1c5632eade4300137266194d18",
        )

    def test_runtime_origins(self):
        profile = json.loads(
            (ROOT / "eval/manifests/postgresql-portability-45.json").read_bytes()
        )
        bom = json.loads((HISTORY / "assets-49/models.cdx.json").read_bytes())
        properties = {
            prop["name"]: prop["value"]
            for component in bom["components"]
            for prop in component["properties"]
        }
        files = self.host["linux"]["files"]
        self.assertEqual(
            files["python3.12"]["sha256"],
            profile["script"]["replace"][
                "a92f0f95e883390c7256b2e441484aac06b1002dbe1d924141a77c8d82f96223"
            ],
        )
        self.assertEqual(
            files["llama-server"]["sha256"], properties["raggard:llama-server-sha256"]
        )
        self.assertEqual(
            files["libgomp.so.1"]["sha256"],
            properties["raggard:libgomp.so.1.0.0-sha256"],
        )
        self.assertLess(self.host["linux"]["mem_kib"], 32 * 1024**2)

    def test_static_requirements_resolve(self):
        files = self.host["linux"]["files"]
        roots = {"python3.12", "llama-server"}
        backends = {name for name in files if name.startswith("libggml-cpu-")}
        self.assertEqual(len(backends), 14)
        for name in backends:
            self.assertIn("libgomp.so.1", files[name]["needs"])
        pending = roots | backends
        visited: set[str] = set()
        while pending:
            name = pending.pop()
            visited.add(name)
            entry = files[name]
            self.assertRegex(entry["sha256"], "^[0-9a-f]{64}$")
            self.assertTrue(entry["origin"])
            self.assertIn(entry["runpath"], [[], ["$ORIGIN"]])
            pending.update(set(entry["needs"]) - visited)
        self.assertEqual(visited, set(files))
        self.assertIn("libllama-server-impl.so", files["llama-server"]["needs"])

    def test_canonical_measurement(self):
        self.assertEqual(
            hashlib.sha256(self.raw.encode()).hexdigest(),
            "ed8457704d678b45d37a8eeba7e2d13a200dee293e831d3fb5fd549255b2539a",
        )
