import importlib.util
import hashlib
import json
import os
import shutil
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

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


class ProvenanceBoundary(unittest.TestCase):
    def cloned_native_profile(self):
        directory = Path(tempfile.mkdtemp(prefix="identity-mutation-", dir="/tmp/raggard-resume-05/pg-lab"))
        native = directory / "native-root"
        shutil.copytree("/tmp/raggard-resume-02/native-root", native, symlinks=True)
        wheels = directory / "artifacts/wheels"
        wheels.mkdir(parents=True)
        for name in ("psycopg-3.3.9-py3-none-any.whl", "psycopg_pool-3.3.3-py3-none-any.whl"):
            shutil.copyfile(Path("/tmp/raggard-resume-02/artifacts/wheels") / name, wheels / name)
        return directory, native

    def test_extra_native_fifo_is_rejected_and_directories_are_permitted(self):
        directory, native = self.cloned_native_profile()
        manifest = Path(__file__).resolve().parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json"
        (native / "empty-synthetic-directory").mkdir()
        self.assertEqual(pg.verify_inputs(native, manifest)["native_member_count"], 1579)
        os.mkfifo(native / "usr/lib/x86_64-linux-gnu/libssl.so.3", 0o600)
        with self.assertRaisesRegex(ValueError, "Unbound files"):
            pg.verify_inputs(native, manifest)

    def test_extra_python_fifo_is_rejected(self):
        directory = Path(tempfile.mkdtemp(prefix="python-file-kind-", dir="/tmp/raggard-resume-05/pg-lab"))
        original_distribution = pg.importlib.metadata.distribution
        distribution = original_distribution("psycopg")
        shutil.copytree(Path(distribution.locate_file("psycopg")), directory / "psycopg", symlinks=True)
        os.mkfifo(directory / "psycopg/unbound.py", 0o600)
        def locate(member):
            return directory / member if member == "psycopg" or member.startswith("psycopg/") else distribution.locate_file(member)
        synthetic_distribution = SimpleNamespace(locate_file=locate)
        def select(name):
            return synthetic_distribution if name == "psycopg" else original_distribution(name)
        manifest = Path(__file__).resolve().parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json"
        with patch.object(pg.importlib.metadata, "distribution", select):
            with self.assertRaisesRegex(ValueError, "Unbound installed Python"):
                pg.verify_inputs(Path("/tmp/raggard-resume-02/native-root"), manifest)

    def test_changed_native_members_fail_before_candidate_execution(self):
        directory, native = self.cloned_native_profile()
        reached = []
        def sentinel(command, env, output, name, timeout):
            reached.append(name)
            raise RuntimeError("test sentinel stopped before candidate execution")
        manifest = Path(__file__).resolve().parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json"
        for index, member in enumerate(("usr/lib/postgresql/16/bin/initdb", "usr/lib/postgresql/16/bin/pg_ctl",
                                       "usr/lib/postgresql/16/bin/postgres", "usr/lib/x86_64-linux-gnu/libpq.so.5.16",
                                       "usr/share/postgresql/16/postgres.bki")):
            with self.subTest(member=member):
                path = native / member
                original = path.read_bytes()
                path.write_bytes(bytes([original[0] ^ 1]) + original[1:])
                try:
                    args = SimpleNamespace(profile="historical16.15", native_root=native, native_manifest=manifest, evidence_dir=directory / f"evidence-{index}")
                    with patch.object(pg, "process", sentinel):
                        self.assertEqual(pg.qualify(args), 2)
                    report = json.loads((args.evidence_dir / "evidence.json").read_text())
                    self.assertIn("Trusted artifact hash mismatch", report["error"]["message"])
                    self.assertEqual(reached, [])
                finally:
                    path.write_bytes(original)

    def test_unpinned_wheel_and_extra_loader_file_are_rejected(self):
        directory, native = self.cloned_native_profile()
        wheel = directory / "artifacts/wheels/psycopg-3.3.9-py3-none-any.whl"
        original = wheel.read_bytes()
        wheel.write_bytes(original + b"synthetic tampering")
        manifest = Path(__file__).resolve().parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json"
        with self.assertRaisesRegex(ValueError, "Wheel is outside the trusted lock"):
            pg.verify_inputs(native, manifest)
        wheel.write_bytes(original)
        (native / "usr/lib/x86_64-linux-gnu/libunexpected.so").write_bytes(b"synthetic non-executable bytes")
        with self.assertRaisesRegex(ValueError, "Unbound files"):
            pg.verify_inputs(native, manifest)

    def test_self_consistent_forged_manifest_cannot_reach_native_execution(self):
        directory = Path(tempfile.mkdtemp(prefix="identity-negative-", dir="/tmp/raggard-resume-05/pg-lab"))
        blob = directory / "not-an-archive"
        blob.write_bytes(b"Synthetic invalid archive. No package bytes.\n")
        records = [{"package": name, "version": "16.15-0ubuntu0.24.04.1", "archive": str(blob),
                    "bytes": blob.stat().st_size, "sha256": hashlib.sha256(blob.read_bytes()).hexdigest()}
                   for name in ("libpq5", "postgresql-16", "postgresql-client-16")]
        manifest = directory / "manifest.json"
        manifest.write_text(json.dumps({"records": records}))
        args = SimpleNamespace(profile="historical16.15", native_root=Path("/tmp/raggard-resume-02/native-root"), native_manifest=manifest,
                               evidence_dir=directory / "evidence")
        reached = []
        def sentinel(command, env, output, name, timeout):
            reached.append(name)
            raise RuntimeError("test sentinel stopped before candidate execution")
        with patch.object(pg, "process", sentinel):
            code = pg.qualify(args)
        self.assertEqual(code, 2)
        self.assertEqual(reached, [], "Forged self-consistent records reached candidate execution")

    def test_retained_profile_reaches_initdb_sentinel(self):
        directory = Path(tempfile.mkdtemp(prefix="identity-positive-", dir="/tmp/raggard-resume-05/pg-lab"))
        args = SimpleNamespace(profile="historical16.15", native_root=Path("/tmp/raggard-resume-02/native-root"),
                               native_manifest=Path(__file__).resolve().parents[3] / "docs/phase0/execution/resume-02/native-artifacts.json",
                               evidence_dir=directory / "evidence")
        reached = []
        def sentinel(command, env, output, name, timeout):
            reached.append(name)
            raise RuntimeError("test sentinel stopped before candidate execution")
        with patch.object(pg, "process", sentinel):
            self.assertEqual(pg.qualify(args), 2)
        self.assertEqual(reached, ["init"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
