import copy
import json
import unittest
from pathlib import Path

from scripts.verify_planning import check_tracks, validate

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_bytes())


class Tracks(unittest.TestCase):
    def setUp(self):
        self.backlog = read("tasks/backlog.yaml")
        self.graph = read("tasks/dependencies.yaml")
        self.tasks = {task["id"]: task for task in self.backlog["tasks"]}

    def errors(self):
        return check_tracks(self.backlog["tasks"], self.graph)

    def graph_errors(self):
        return validate(
            ROOT,
            read("docs/traceability/requirements.json"),
            self.backlog,
            self.graph,
            check_render=False,
        )

    def test_production_approval_stays_mandatory(self):
        self.tasks["RG-P0-FOUNDATION"]["dependencies"] = ["RG-GATE-ARCH"]
        self.assertTrue(
            any("missing mandatory gates" in e for e in self.graph_errors())
        )

    def bypass(self, name):
        self.tasks[name]["dependencies"] = ["RG-GATE-IMPLEMENT"]
        self.tasks[name]["engineering_dependencies"] = ["RG-GATE-ARCH"]
        self.graph["dependencies"][name] = ["RG-GATE-IMPLEMENT"]
        self.graph["engineering_dependencies"][name] = ["RG-GATE-ARCH"]

    def test_consistent_mirrors_must_retain_foundation(self):
        self.bypass("RG-P0-DATABASE")
        self.assertIn("RG-P0-DATABASE skips foundation", self.graph_errors())

    def test_acceptance_must_still_cover_all_local_components(self):
        self.bypass("RG-P0-EVALUATION")
        self.bypass("RG-P0-SECURITY-REGRESSION")
        self.assertIn("acceptance skips RG-P0-TEMPLATES", self.graph_errors())

    def test_independent_work_and_release(self):
        edges = self.graph["engineering_dependencies"]
        self.assertEqual(edges["RG-P0-FOUNDATION"], ["RG-GATE-ARCH"])
        self.assertEqual(edges["RG-P0-DATABASE"], ["RG-P0-FOUNDATION"])
        self.assertNotIn("RG-P0-RELEASE", edges)
        for key in ("RG-DEV-LOCAL", "RG-EVAL-PLATFORM", "RG-EVAL-RUNTIME"):
            self.assertIn("RG-GATE-ARCH", self.tasks[key]["dependencies"])
            self.assertNotIn("RG-P0-DEPS", self.tasks[key]["dependencies"])
        self.assertEqual(self.errors(), [])

    def test_matching_mirrors_cannot_remove_technical_dependencies(self):
        task = self.tasks["RG-P0-DATABASE"]
        task["engineering_dependencies"] = []
        self.graph["engineering_dependencies"][task["id"]] = []
        self.assertIn("engineering track differs at RG-P0-DATABASE", self.errors())

    def test_local_cannot_promote_or_skip_prerequisites(self):
        self.tasks["RG-DEV-LOCAL"]["dependencies"] = ["RG-GATE-ARCH"]
        self.tasks["RG-P0-ACCEPTANCE"]["engineering_dependencies"] = []
        self.graph["engineering_dependencies"]["RG-P0-ACCEPTANCE"] = []
        errors = self.errors()
        self.assertIn("component track differs at RG-DEV-LOCAL", errors)
        self.assertIn("engineering track differs at RG-P0-ACCEPTANCE", errors)

    def test_missing_or_drifted_mirror(self):
        original = self.graph.pop("engineering_dependencies")
        self.assertIn("engineering track mirror differs", self.errors())
        self.graph["engineering_dependencies"] = copy.deepcopy(original)
        self.graph["engineering_dependencies"]["RG-P0-SOURCE"] = []
        self.assertIn("engineering track mirror differs", self.errors())

    def test_renaming_a_release_phase_cannot_remove_its_gates(self):
        self.tasks["RG-P0-RELEASE"]["phase"] = "evaluation"
        self.assertIn("production track differs at RG-P0-RELEASE", self.errors())

    def test_cannot_replace_acceptance_with_component_checks(self):
        self.tasks["RG-P0-RELEASE"]["dependencies"] = ["RG-GATE-IMPLEMENT"]
        self.graph["dependencies"]["RG-P0-RELEASE"] = ["RG-GATE-IMPLEMENT"]
        self.assertIn("production track differs at RG-P0-RELEASE", self.errors())

    def test_missing_release_task(self):
        self.backlog["tasks"].remove(self.tasks["RG-P0-RELEASE"])
        self.assertIn("production track differs at RG-P0-RELEASE", self.errors())
