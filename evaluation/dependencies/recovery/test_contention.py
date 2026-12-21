"""Check fresh cross-connection observations against the pinned recovery fixture."""

import unittest
from hashlib import sha256

from evaluation.dependencies.recovery.test_ledger import evidence, procedure


class ConcurrentRecovery(unittest.TestCase):
    def setUp(self):
        self.live = evidence("recovery-multi")

    def test_contender_waits_and_observes_the_committed_state(self):
        holder, peer = self.live["connections"]
        self.assertNotEqual(holder, peer)
        self.assertEqual(self.live["blockers"], [[holder]] * 3)
        self.assertEqual(
            self.live["attempts"],
            [
                ["revoke", None, 0, 0, 1, [21, 12, 67]],
                ["rollback", 1, 1, 0, 1, [21, 12, 67]],
                ["commit", 1, 0, 1, 2, [24, 7, 69]],
            ],
        )

    def test_same_inputs_controls_and_outcomes(self):
        previous = evidence("recovery")
        self.assertNotEqual(self.live["started"], previous["started"])
        self.assertEqual(len(set(self.live["pids"])), 3)
        for key in previous.keys() - {"pids", "started", "child_sha256"}:
            self.assertEqual(self.live[key], previous[key], key)

    def test_executed_child_matches_pinned_recipe(self):
        trial = procedure("recovery")
        new = procedure("recovery-multi")
        self.assertIn(sha256(trial.encode()).hexdigest(), new)
        self.assertIn(self.live["recovery_sql"], new)
        identity = (
            procedure("postgres-portability-45")
            .split('identity="""', 1)[1]
            .split('"""', 1)[0]
        )
        startup = (
            procedure("postgres-recovery-50")
            .split("child=identity+r'''", 1)[1]
            .split('with server("immediate"', 1)[0]
        )
        first = (
            procedure("postgres-cutover-56")
            .split("$body = @'\n", 1)[1]
            .split('with server("fast",run.root/"switch.log")', 1)[0]
        )
        cases = trial.split("$cases = @'\n", 1)[1].split("\n'@", 1)[0]
        before = identity + startup + first + cases + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            sha256(before.encode()).hexdigest(), evidence("recovery")["child_sha256"]
        )
        races = new.split("$races = @'\n", 1)[1].split("\n'@", 1)[0]
        anchor = """    assert scalar(db,"SELECT recover_read('rg_alpha')")==1"""
        self.assertEqual(before.count(anchor), 1)
        after = before.replace(anchor, races)
        guard = f'        assert result["recovery_sql"]=="{self.live["recovery_sql"]}"'
        self.assertIn(guard, new)
        apply_sql = "        db.execute(script)"
        after = after.replace(apply_sql, guard + "\n" + apply_sql)
        self.assertEqual(sha256(after.encode()).hexdigest(), self.live["child_sha256"])
