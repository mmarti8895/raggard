"""Offline checks for the PostgreSQL staging boundary."""

import io
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from evaluation.dependencies import verified_profile as profile


class VerifiedProfileTests(unittest.TestCase):
    def setUp(self):
        directory = Path(__file__).parent
        self.roots = (directory / "postgres.in").read_text("utf-8")
        self.lock = (directory / "postgres.lock").read_text("utf-8")
        self.inventory = profile.INVENTORY.read_bytes()

    def test_staging_input_matches_all_reviewed_wheels(self):
        output = io.StringIO()
        with redirect_stdout(output):
            runpy.run_path(profile.__file__, run_name="__main__")
        lines = output.getvalue().splitlines()
        expected = [line for line in self.lock.splitlines() if not line.startswith("#")]
        self.assertEqual(lines, expected)
        self.assertEqual(
            profile.verified(self.roots, "# extra note\n" + self.lock, self.inventory),
            expected,
        )
        self.assertEqual(len(lines), 60)
        names = {line.split("==")[0] for line in lines}
        self.assertTrue(names.isdisjoint({"diskcache", "dspy"}))

    def test_historical_dependencies_cannot_reenter_the_active_profile(self):
        for name in ("diskcache==5.6.3", "dspy==3.5.0"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "roots"):
                profile.verified(self.roots + name + "\n", self.lock, self.inventory)
            addition = f"{name} --hash=sha256:{'0' * 64}\n"
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "lock"):
                profile.verified(self.roots, self.lock + addition, self.inventory)

    def test_missing_duplicate_changed_and_unpinned_inputs_fail(self):
        first = self.lock.splitlines(keepends=True)[1]
        for lock in (
            self.lock.replace(first, ""),
            self.lock + first,
            self.lock.replace("sha256:", "sha256:0", 1),
            self.lock + "-r other.txt\n",
        ):
            with self.assertRaisesRegex(ValueError, "lock"):
                profile.verified(self.roots, lock, self.inventory)
        with self.assertRaisesRegex(ValueError, "roots"):
            profile.verified(self.roots * 2, self.lock, self.inventory)

    def test_replaced_inventory_cannot_authorize_new_packages(self):
        with self.assertRaisesRegex(ValueError, "inventory"):
            profile.verified(self.roots, self.lock, self.inventory + b" ")
