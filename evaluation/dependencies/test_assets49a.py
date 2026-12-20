"""Check the upstream embedding receipts against Raggard's evaluation inventory."""

import json
import unittest
from pathlib import Path

EXECUTION = Path(__file__).resolve().parents[2] / "docs/phase0/execution"


class EmbeddingProvenance(unittest.TestCase):
    def setUp(self):
        bom = json.loads((EXECUTION / "assets-49/models.cdx.json").read_bytes())
        self.items = {row["name"]: row for row in bom["components"]}
        self.receipt = json.loads((EXECUTION / "assets-49a/receipt.json").read_bytes())

    def test_both_npm_subjects_and_source_license_match_the_package(self):
        npm = self.receipt["npm"]
        item = self.items["@huggingface/tokenizers"]
        expected = {
            "name": f"pkg:npm/%40huggingface/tokenizers@{item['version']}",
            "digest": {"sha512": item["hashes"][0]["content"]},
        }
        self.assertEqual(
            npm["subjects"],
            {
                "https://github.com/npm/attestation/tree/main/specs/publish/v0.1": [
                    expected
                ],
                "https://slsa.dev/provenance/v1": [expected],
            },
        )
        self.assertEqual(npm["workflowInput"], npm["tagParent"])
        self.assertNotEqual(npm["workflowInput"], npm["releaseCommit"])
        notices = {p["name"]: p["value"] for p in item["properties"]}
        self.assertEqual(npm["licenseSha256"], notices["raggard:notice-sha256"])

    def test_potion_selection_matches_the_pinned_revision(self):
        potion = self.receipt["potion"]
        files = potion["selected"]
        self.assertEqual(
            set(files), {"model.safetensors", "tokenizer.json", "tokenizer_config.json"}
        )
        for name, file in files.items():
            item = self.items[name]
            self.assertEqual(potion["revision"], item["version"])
            self.assertEqual(
                item["hashes"], [{"alg": "SHA-256", "content": file["sha256"]}]
            )
            props = {p["name"]: p["value"] for p in item["properties"]}
            self.assertEqual(str(file["bytes"]), props["raggard:bytes"])
        self.assertEqual(files["model.safetensors"]["sha256"], potion["lfsSha256"])
