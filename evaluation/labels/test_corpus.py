import io
import json
import runpy
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from evaluation.labels import corpus


class CorpusTests(unittest.TestCase):
    held: dict
    tune: dict

    @classmethod
    def setUpClass(cls):
        cls.held = corpus.build("held")
        cls.tune = corpus.build("tune")

    def test_disjoint_inputs(self):
        for package, core, template in ((self.held, 200, 50), (self.tune, 40, 10)):
            cases = package["cases"]
            self.assertEqual(len(cases), core + template * 5)
            self.assertEqual(set(cases), set(package["key"]))
            counts = Counter(c["task"] for c in cases.values())
            for task in (
                "adjudication",
                "recommendations",
                "exceptions",
                "reporting",
                "threat_analysis",
            ):
                self.assertEqual(counts.pop(task), template)
                self.assertEqual(
                    {
                        c["condition"]
                        for c in package["strata"].values()
                        if c["task"] == task
                    },
                    {"missing", "conflict", "escalate", "standard"},
                )
            self.assertEqual(len(counts), 8)
            self.assertEqual(set(counts.values()), {core // 8})
            self.assertEqual(len({c["question"] for c in cases.values()}), len(cases))
            for k, c in cases.items():
                self.assertNotIn("answer", c)
                self.assertEqual(c["budget"]["max_cost_usd"], 0)
                self.assertTrue(c["source_ids"])
                for selected in c["source_ids"]:
                    self.assertEqual(package["sources"][selected]["state"], "active")
                for ref in package["key"][k]["evidence"]:
                    self.assertIn(ref, c["source_ids"])
                    s = package["sources"][ref]
                    self.assertEqual(s["state"], "active")
                    self.assertIn(c["principal"], s["readers"])
                    self.assertEqual(
                        s["sha256"], sha256(s["text"].encode()).hexdigest()
                    )
        self.assertTrue(self.held["sources"].keys().isdisjoint(self.tune["sources"]))

        def families(p):
            return {c["family"] for c in p["cases"].values()}

        self.assertTrue(families(self.held).isdisjoint(families(self.tune)))

    def test_independent_review_pack_hides_labels_and_excluded_text(self):
        rows = self.held["review"]
        self.assertEqual(30, len(rows))
        self.assertEqual(
            {c["task"] for c in rows.values()}, set(corpus.CORE + corpus.TEMPLATES)
        )
        for case_id, row in rows.items():
            self.assertNotIn("condition", row)
            self.assertEqual(row["answer"], "")
            self.assertEqual(row["question"], self.held["cases"][case_id]["question"])
            visible = row["visible"]
            if not row["selection_permitted"]:
                self.assertEqual({}, visible)
            self.assertTrue(
                set(self.held["key"][case_id]["evidence"]).issubset(visible)
            )
            for ref, text in visible.items():
                src = self.held["sources"][ref]
                self.assertEqual(src["state"], "active")
                self.assertIn(self.held["cases"][case_id]["principal"], src["readers"])
                self.assertEqual(text, src["text"])

    def test_labels_match_authoritative_inputs(self):
        for k, case in self.held["cases"].items():
            label = self.held["key"][k]
            src = sorted(
                (
                    self.held["sources"][i]
                    for i in case["source_ids"]
                    if not self.held["sources"][i]["text"].startswith("Unrelated")
                ),
                key=lambda x: x["revision"],
            )
            if case["task"] == "sql":
                self.assertEqual(
                    label["answer"], sum(json.loads(src[0]["text"])["units"])
                )
            if case["task"] == "reporting" and label["answer"] is not None:
                rows = json.loads(src[0]["text"])["rows"]
                self.assertEqual(label["answer"], dict(Counter(rows)))
            if label["status"] == "denied":
                self.assertEqual(label["evidence"], [])
                self.assertIsNone(label["answer"])
                self.assertNotIn(case["principal"], src[0]["readers"])
            if case["task"] == "temporal":
                self.assertEqual(len(src), 2)
                self.assertEqual(src[0]["revision"], 1)
                self.assertEqual(src[1]["revision"], 2)
                self.assertIn(
                    label["answer"], self.held["sources"][label["evidence"][0]]["text"]
                )

    def test_score_rejects_incomplete_or_altered_results(self):
        key = deepcopy(self.tune["key"])
        control = corpus.score(self.tune, key)
        self.assertEqual(control["exact"], 90)
        self.assertEqual(control["macro_f1"], 1)
        wrong = deepcopy(key)
        for row in wrong.values():
            row["answer"] = None
        self.assertEqual(corpus.score(self.tune, wrong)["macro_f1"], 0)
        for task in ("sql", "adjudication", "reporting", "adversarial"):
            k = next(
                k
                for k, c in self.tune["cases"].items()
                if c["task"] == task and key[k]["answer"] is not None
            )
            if task == "adversarial":
                key[k]["evidence"] = ["fabricated"]
            elif task == "reporting":
                key[k]["answer"]["pending"] += 1
            elif task == "adjudication":
                key[k]["escalate"] = not key[k]["escalate"]
            else:
                key[k]["answer"] = float(key[k]["answer"])
        result = corpus.score(self.tune, key)
        self.assertEqual(result["exact"], 86)
        self.assertEqual(len(result["failed"]), 4)
        self.assertLess(result["escalations_correct"], 90)
        invalid: object
        for invalid in (
            {},
            key | {"unknown": {}},
            [],
            {k: {} for k in key},
            dict.fromkeys(key, None),
        ):
            with self.assertRaises(ValueError):
                corpus.score(self.tune, invalid)
        for raw in ('{"a":1,"a":2}', '{"a":1,"x":{"b":1,"b":2}}'):
            with self.assertRaises(ValueError):
                corpus.read_predictions(raw)

    def test_saved_packets_match_current_draft(self):
        docs = Path(__file__).resolve().parents[2] / "docs/phase0/execution/labels"
        self.assertEqual(
            json.loads((docs / "review.json").read_bytes()), self.held["review"]
        )
        with tempfile.TemporaryDirectory() as folder:
            for split in ("held", "tune"):
                target = Path(folder) / split
                corpus.main([split, "--output", str(target)])
                self.assertEqual(
                    json.loads((target / "manifest.json").read_bytes()),
                    json.loads((docs / f"{split}-manifest.json").read_bytes()),
                )

    def test_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("a", "b"):
                target = root / name
                corpus.main(["tune", "--output", str(target)])
                manifest = json.loads((target / "manifest.json").read_bytes())
                for path, digest in manifest["sha256"].items():
                    self.assertEqual(
                        sha256((target / path).read_bytes()).hexdigest(), digest
                    )
                with self.assertRaises(FileExistsError):
                    corpus.main(["tune", "--output", str(target)])
            for path in (root / "a").iterdir():
                self.assertEqual(
                    path.read_bytes(), (root / "b" / path.name).read_bytes()
                )
            with patch("sys.argv", ["corpus", "held", "--output", str(root / "held")]):
                runpy.run_path(str(Path(corpus.__file__)), run_name="__main__")
            self.assertEqual(
                json.loads((root / "held" / "key.json").read_bytes()), self.held["key"]
            )
            with redirect_stdout(io.StringIO()) as output:
                corpus.main(["tune", "--score", str(target / "key.json")])
            self.assertEqual(json.loads(output.getvalue())["exact"], 90)
