import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("pg_qualification", Path(__file__).with_name("qualify.py"))
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)


class ObservationOracles(unittest.TestCase):
    def test_prepared_growth_and_bounded_control(self):
        for counts, expected in [((0, 10, 20), "behavior_failure"), ((0, 0, 0), "pass")]:
            with self.subTest(counts=counts):
                samples = tuple(pg.PreparedObservation(i, n) for i, n in zip((0, 10, 20), counts))
                self.assertEqual(pg.check_prepared_growth(samples, 0), expected)

    def test_missing_prepared_samples_are_setup_failure(self):
        self.assertEqual(pg.check_prepared_growth((), 0), "setup_failure")
        self.assertEqual(pg.check_prepared_growth((pg.PreparedObservation(0, 0),), 0), "setup_failure")

    def test_wrong_iterations_or_negative_counts_are_setup_failure(self):
        for samples in [
            ((0, 0), (1, 0), (2, 0)),
            ((0, 0), (10, -1), (20, 0)),
        ]:
            with self.subTest(samples=samples):
                self.assertEqual(pg.check_prepared_growth(tuple(pg.PreparedObservation(*s) for s in samples), 0), "setup_failure")

    def test_marker_leak_and_reset_control(self):
        for marker, expected in [("synthetic-tenant-a", "behavior_failure"), ("", "pass"), (None, "pass")]:
            with self.subTest(marker=marker):
                samples = (pg.MarkerObservation("set", 321, "synthetic-tenant-a"), pg.MarkerObservation("reused", 321, marker))
                self.assertEqual(pg.check_marker_reset(samples), expected)

    def test_replacement_connection_does_not_prove_reset(self):
        samples = (pg.MarkerObservation("set", 321, "synthetic-tenant-a"), pg.MarkerObservation("reused", 322, ""))
        self.assertEqual(pg.check_marker_reset(samples), "setup_failure")

    def test_marker_requires_successful_write_and_phase_order(self):
        for first in [pg.MarkerObservation("set", 321, ""), pg.MarkerObservation("reused", 321, "synthetic-tenant-a")]:
            with self.subTest(first=first):
                self.assertEqual(pg.check_marker_reset((first, pg.MarkerObservation("reused", 321, ""))), "setup_failure")

    def test_pool_close_and_leaked_worker_control(self):
        events = ("blocked", "cancelled", "reused", "closed")
        self.assertEqual(pg.check_pool_lifecycle(pg.LifecycleObservation(events, 42, ())), "pass")
        self.assertEqual(pg.check_pool_lifecycle(pg.LifecycleObservation(events, 42, ("worker",))), "behavior_failure")

    def test_pool_missing_cancellation_barrier_is_setup_failure(self):
        observation = pg.LifecycleObservation(("cancelled", "reused", "closed"), 42, ())
        self.assertEqual(pg.check_pool_lifecycle(observation), "setup_failure")

    def test_pool_failed_reuse_is_behavior_failure(self):
        observation = pg.LifecycleObservation(("blocked", "cancelled", "reused", "closed"), 41, ())
        self.assertEqual(pg.check_pool_lifecycle(observation), "behavior_failure")

    def test_stalled_connect_requires_handshake_and_cancellation_evidence(self):
        self.assertEqual(pg.check_stalled_connect([], True, -15), "setup_failure")
        self.assertEqual(pg.check_stalled_connect([{"event": "accepted_startup"}], True, -15), "setup_failure")
        events = [{"event": "accepted_startup"}, {"event": "main_error"},
                  {"event": "cancellation_snapshot", "workers": [{"name": "rgpg05-stalled-worker-0", "cancelling": 1, "done": False}]}]
        self.assertEqual(pg.check_stalled_connect(events, True, -15), "behavior_failure")

    def test_stalled_connect_rejects_unrelated_exit_and_accepts_managed_control(self):
        self.assertEqual(pg.check_stalled_connect([], False, 0), "setup_failure")
        events = [{"event": "accepted_startup"}, {"event": "main_error"}, {"event": "explicit_close"}, {"event": "error_propagated"}]
        self.assertEqual(pg.check_stalled_connect(events, False, 0), "pass")
        self.assertEqual(pg.check_stalled_connect(events, False, 1), "setup_failure")

    def test_suite_rejects_missing_duplicate_and_relabelled_controls(self):
        cases = [{"id": name, "expected": expected, "status": expected} for name, expected in pg.EXPECTED_CASES.items()]
        self.assertEqual(pg.check_suite(cases), "expected_observations")
        self.assertEqual(pg.check_suite([]), "setup_failure")
        self.assertEqual(pg.check_suite(cases[:-1]), "setup_failure")
        self.assertEqual(pg.check_suite(cases + cases[:1]), "setup_failure")
        altered = [dict(case) for case in cases]
        altered[0].update(expected="behavior_failure", status="behavior_failure")
        self.assertEqual(pg.check_suite(altered), "unexpected_observation")

    def test_capture_retains_literal_output_and_marks_overflow(self):
        root = Path("/tmp/raggard-resume-05/pg-lab")
        root.mkdir(parents=True, exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix="oracle-", dir=root))
        env = {"PATH": "/usr/bin:/bin"}
        normal = pg.process([sys.executable, "-I", "-B", "-c", "print('synthetic output')"], env, directory, "normal", 2)
        self.assertEqual((directory / normal["stdout"]).read_text(), "synthetic output\n")
        self.assertEqual((normal["exit_code"], normal["timed_out"], normal["output_limited"]), (0, False, False))
        overflow = pg.process([sys.executable, "-I", "-B", "-c", "print('x'*70000)"], env, directory, "overflow", 2)
        self.assertTrue(overflow["output_limited"])
        self.assertEqual((directory / overflow["stdout"]).stat().st_size, 65536)


if __name__ == "__main__":
    unittest.main(verbosity=2)
