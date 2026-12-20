"""Check the selected parents of every retained migration rehearsal."""

import hashlib
import json
import unittest

from evaluation.dependencies.verified_profile import HERE, INVENTORY, verified

HISTORY = INVENTORY.parents[1]


class MigrationRoutes(unittest.TestCase):
    def setUp(self):
        raw = INVENTORY.read_bytes()
        verified(
            (HERE / "postgres.in").read_text(encoding="utf8"),
            (HERE / "postgres.lock").read_text(encoding="utf8"),
            raw,
        )
        bom = json.loads(raw)
        self.artifacts = {c["name"]: c for c in bom["components"]}
        self.edges = {r["ref"]: set(r["dependsOn"]) for r in bom["dependencies"]}
        self.roots = self.edges.pop("postgres-evaluation")
        prior = (HISTORY / "maintenance-02/migration/assessment.json").read_text(
            encoding="utf8"
        )
        self.assertEqual(
            hashlib.sha256(prior.encode()).hexdigest(),
            "0827df253a3de6466931daa9445c822d2e93690f0a19c34dacfc742777de28ab",
        )
        self.history = {p["name"]: p for p in json.loads(prior)["packages"]}

    def closure(self, root: str) -> set[str]:
        pending = {root}
        reached: set[str] = set()
        while pending:
            name = pending.pop()
            reached.add(name)
            pending.update(self.edges[name] - reached)
        return reached

    def test_exact_active_migration_paths(self):
        self.assertEqual(self.edges.keys(), self.artifacts.keys())
        self.assertEqual(sum(map(len, self.edges.values())), 115)
        self.assertEqual(len(self.artifacts), 60)
        self.assertEqual(len(self.history.keys() - self.artifacts.keys()), 11)
        self.assertEqual(
            self.roots, {n for n in self.artifacts if self.history[n]["direct"]}
        )
        for name, item in self.artifacts.items():
            old = self.history[name]
            self.assertEqual(item["version"], old["version"])
            self.assertEqual(
                item["hashes"], [{"alg": "SHA-256", "content": old["wheel_sha256"]}]
            )
            self.assertEqual(old["next_verification"]["task"], "4.2")
            parents = {p for p, children in self.edges.items() if name in children}
            self.assertEqual(
                parents, set(old["declared_selected_parents"]) & self.artifacts.keys()
            )

    def test_both_selections_match_all_and_only_reachable_wheels(self):
        pg = json.loads((HISTORY / "postgres-namespace-11/closure.json").read_bytes())
        mcp = json.loads((HISTORY / "mcp-closure-46/wheels.json").read_bytes())
        for root, pins in [
            ("langgraph-checkpoint-postgres", [p["sha256"] for p in pg]),
            ("mcp", list(mcp.values())),
        ]:
            self.assertCountEqual(
                pins, [self.history[n]["wheel_sha256"] for n in self.closure(root)]
            )
        self.assertEqual(
            self.artifacts.keys()
            - self.closure("langgraph-checkpoint-postgres")
            - self.closure("mcp"),
            {
                "annotated-doc",
                "fastapi",
                "langgraph",
                "langgraph-prebuilt",
                "langgraph-sdk",
            },
        )

    def test_workflow_selection_and_probe(self):
        target = HISTORY / "workflow-54"
        selection = (target / "wheels.json").read_text(encoding="utf8")
        expected = self.closure("fastapi") | self.closure("langgraph")
        self.assertCountEqual(
            json.loads(selection).values(),
            [self.history[name]["wheel_sha256"] for name in expected],
        )
        procedure = (target / "REPRODUCE.md").read_text(encoding="utf8")
        for text in (
            selection,
            (HERE / "workflow_qualification/probe.py").read_text(encoding="utf8"),
            (HISTORY / "mcp-48/REPRODUCE.md").read_text(encoding="utf8"),
        ):
            self.assertIn(hashlib.sha256(text.encode()).hexdigest(), procedure)

    def test_saved_rehearsal_matrix(self):
        matrix = (
            (HISTORY / "migration-53/routes.tsv")
            .read_text(encoding="utf8")
            .splitlines()
        )
        self.assertEqual(matrix[0], "wheel\tboundary\tdirect parents\tselected roots")
        rows = []
        for name in sorted(self.artifacts):
            parents = sorted(
                p for p, children in self.edges.items() if name in children
            )
            roots = sorted(root for root in self.roots if name in self.closure(root))
            self.assertTrue(roots)
            rows.append(
                "\t".join(
                    [
                        name,
                        self.history[name]["boundary_class"],
                        ",".join(parents),
                        ",".join(roots),
                    ]
                )
            )
        self.assertEqual(matrix[1:], rows)
