"""Reconcile the local-model inventory with the loader, lock and approved downloads."""

import base64
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/phase0/execution/assets-49"
TOKENIZER = "@huggingface/tokenizers"


class LocalModelInventory(unittest.TestCase):
    def setUp(self):
        self.bom = json.loads((EVIDENCE / "models.cdx.json").read_bytes())
        self.items = {row["name"]: row for row in self.bom["components"]}
        self.assertEqual(len(self.items), 8)
        self.assertEqual(len(self.bom["components"]), 8)
        self.runtime = json.loads(
            (
                ROOT
                / "openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json"
            ).read_bytes()
        )

    def test_evaluation_boundaries(self):
        self.assertEqual(
            self.bom["metadata"]["properties"],
            [
                {"name": "raggard:scope", "value": "local evaluation only"},
                {"name": "raggard:qualification", "value": "withheld"},
            ],
        )
        for name, item in self.items.items():
            self.assertEqual(item["bom-ref"], name)
        self.assertEqual(self.bom["compositions"], [{"aggregate": "incomplete"}])

    def test_four_downloads(self):
        self.assertEqual(len(self.runtime["artifacts"]), 4)
        for archive in self.runtime["artifacts"]:
            item = self.items[archive["name"]]
            self.assertEqual(
                item["hashes"], [{"alg": "SHA-256", "content": archive["sha256"]}]
            )
            self.assertEqual(
                item["externalReferences"],
                [{"type": "distribution", "url": archive["url"]}],
            )
            props = {p["name"]: p["value"] for p in item["properties"]}
            self.assertEqual(props["raggard:bytes"], str(archive["bytes"]))

    def test_embedding_loader(self):
        loader = (ROOT / "nexus/agents/potion.mjs").read_text(encoding="utf8")
        [revision] = re.findall(r'const revision = "([a-f0-9]{40})"', loader)
        rows = re.findall(r'"([^"]+)": \[\s*(\d+),\s*"([a-f0-9]{64})"', loader)
        self.assertEqual(len(rows), 3)
        for name, size, digest in rows:
            item = self.items[name]
            self.assertEqual(item["version"], revision)
            self.assertEqual(
                item["externalReferences"],
                [
                    {
                        "type": "distribution",
                        "url": f"https://huggingface.co/minishlab/potion-base-8M/resolve/{revision}/{name}",
                    }
                ],
            )
            self.assertEqual(item["hashes"], [{"alg": "SHA-256", "content": digest}])
            self.assertEqual(
                item["properties"],
                [
                    {"name": "raggard:bytes", "value": size},
                    {"name": "raggard:license-source", "value": "model card only"},
                ],
            )
            self.assertEqual(item["licenses"], [{"license": {"id": "MIT"}}])

    def test_tokenizer_integrity(self):
        lock = json.loads((ROOT / "nexus/package-lock.json").read_bytes())["packages"][
            "node_modules/" + TOKENIZER
        ]
        item = self.items[TOKENIZER]
        self.assertEqual(item["version"], lock["version"])
        [sri] = item["hashes"]
        self.assertEqual(
            sri,
            {
                "alg": "SHA-512",
                "content": base64.b64decode(
                    lock["integrity"].removeprefix("sha512-")
                ).hex(),
            },
        )
        self.assertEqual(
            item["externalReferences"],
            [{"type": "distribution", "url": lock["resolved"]}],
        )
        self.assertEqual(item["licenses"], [{"license": {"id": lock["license"]}}])

    def test_notices_and_runtime_members(self):
        llama, qwen, gomp, base = (
            self.items[a["name"]] for a in self.runtime["artifacts"]
        )
        self.assertEqual(llama["version"], self.runtime["llama.cpp"]["tag"])
        self.assertEqual(
            qwen["version"],
            self.runtime["Qwen"]["metadata"].split("/")[-1].split("?")[0],
        )
        for package in (gomp, base):
            self.assertEqual(package["version"], package["name"].split("_")[1])
        notices = [
            (llama, "94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d"),
            (qwen, "832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e"),
            (
                self.items[TOKENIZER],
                "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4",
            ),
            (base, "20390f8a6f3b1e4d7cb45dd8652dabb259bbef688cbad839bcdb0b9ba7252f79"),
        ]
        for item, digest in notices:
            self.assertIn(
                {"name": "raggard:notice-sha256", "value": digest}, item["properties"]
            )
        self.assertIn(
            {"name": "raggard:notice-provider", "value": base["name"]},
            gomp["properties"],
        )
        self.assertIn(
            {
                "name": "raggard:llama-server-sha256",
                "value": self.runtime["llama.cpp"]["serverSha256"],
            },
            llama["properties"],
        )
        self.assertIn(
            {
                "name": "raggard:libgomp.so.1.0.0-sha256",
                "value": "9764c1d108d206ca681320d9111fbba20797e85e021198354dbc75a256dd1402",
            },
            gomp["properties"],
        )
        for item, source in [(llama, "llama.cpp"), (qwen, "Qwen")]:
            self.assertEqual(
                item["licenses"], [{"license": {"id": self.runtime[source]["license"]}}]
            )
        self.assertEqual(
            gomp["licenses"], [{"expression": self.runtime["Ubuntu"]["libgompLicense"]}]
        )
        self.assertNotIn("licenses", base)
