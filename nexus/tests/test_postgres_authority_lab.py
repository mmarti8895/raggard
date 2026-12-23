"""Synthetic trusted-channel and artifact vectors. No runtime restoration."""

import runpy
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from unittest import TestCase
from unittest.mock import patch

from nexus.tests import postgres_authority_lab as lab
from nexus.tests.test_postgres_authority import LAUNCH, PROFILE, Lab

LIB = "native/usr/lib/x86_64-linux-gnu/libpq.so"
SCRIPT = "nexus/tests/postgres_authority_lab.py"


def file(name):
    return lab.Member(name, sha256(name.encode()).hexdigest())


def inputs():
    files = [file("native/fixture/" + str(i)) for i in range(1939)]
    files.extend(
        (
            lab.Member(
                "native/usr/share/doc/postgresql-16/README.Debian.gz",
                "",
                "../postgresql-common/README.Debian.gz",
            ),
            file(LIB + ".5.16"),
            lab.Member(LIB + ".5", "", "libpq.so.5.16"),
            lab.Member(LIB, "", "libpq.so.5"),
            file("native/usr/lib/postgresql/16/bin/postgres"),
            file("native/usr/lib/postgresql/16/bin/initdb"),
        )
    )
    files.extend(
        file(name)
        for name in (
            "host/usr/bin/python3.12",
            "host/usr/bin/dpkg-deb",
            "host/loader",
            "nexus/postgres_authority.py",
            SCRIPT,
            "wheels/psycopg",
            "wheels/psycopg-pool",
            "wheels/typing-extensions",
            "evaluation/dependencies/postgres.lock",
            "archives/postgresql-16",
            "archives/postgresql-client-16",
            "archives/libpq5",
            "python/psycopg",
            "python/typing-extensions",
            "host/libraries",
            "host/stdlib",
            "proof/wsl-29",
            "proof/portability-45",
            "proof/sbom",
            "proof/advisories",
            "proof/licenses",
        )
    )
    return lab.Inputs("worker-a", "owned-root", "custodian", tuple(files))


class Supervisor(Lab):
    def __init__(self):
        super().__init__()
        self.inputs = inputs()
        self.limits = lab.Limits(
            500, 100, 200, 1000000, 50000, 20000, 3000, 1, 1, 50, 40, 1000, 10000
        )
        self.pin()
        self.snapshot = lab.Snapshot(
            self.inputs,
            self.launch,
            100,
            0o500,
            "/usr/bin/python3.12",
            ("-I", "-S", "-B"),
            "python",
            LIB + ".5.16",
            160016,
            True,
            True,
            True,
            True,
            True,
            True,
            True,
            True,
            0,
            0,
            lab.Usage(50, 999, 200, 100, 40, 1, 1, 2),
        )
        self.events = []
        self.available = True
        self.gate = lab.RootGate(self.inputs.root)
        self.scratch = set()
        self.proof_record = lab.Disposal(
            self.launch, "owned-root", "observer", 0, 0, None
        )

    def pin(self):
        self.profile = replace(
            PROFILE,
            purpose="preflight",
            rights=("test",),
            runtime=self.inputs.digest(),
            limits=self.limits.digest(),
        )
        self.launch = replace(LAUNCH, purpose="preflight", digest=self.profile.digest())
        self.live = replace(
            self.live,
            launch=self.launch,
            runtime=self.profile.runtime,
            rights=("test",),
        )

    def reserve(self, launch, root, deadline):
        if self.now >= deadline:
            return False
        if root != self.inputs.root or not self.available or not self.consume(launch):
            return False
        self.available = False
        return True

    def release(self, proof, deadline):
        self.available = proof == self.proof_record and self.now <= deadline
        return self.available

    def quarantine(self, launch, root):
        self.available = False

    def request(self):
        return lab.Request(self.profile, self.launch, self.inputs, self.limits)

    def inspect(self, launch, deadline):
        self.events.append(("inspect", deadline))
        self.scratch.add(launch)
        return self.snapshot

    def dispose(self, launch, deadline):
        self.events.append(("dispose", deadline))
        self.scratch.discard(launch)

    def confirm_empty(self, launch, deadline, challenge):
        self.events.append(("confirm", deadline))
        self.proof_record = replace(
            self.proof_record,
            observed=self.now,
            challenge=challenge,
            remaining=len(self.scratch)
            if self.scratch
            else self.proof_record.remaining,
        )
        return self.proof_record

    def check(self):
        return lab.preflight(self.request(), self)


class PreflightTests(TestCase):
    def setUp(self):
        self.s = Supervisor()

    def test_unapproved_tenant_cannot_inspect(self):
        self.s.live = replace(
            self.s.live, launch=replace(self.s.launch, tenant="other")
        )
        self.assertEqual(self.s.check(), "DENIED")
        self.assertEqual(self.s.events, [])
        self.assertFalse(self.s.used)

    def test_isolated_run_is_single_use_and_disposed(self):
        self.assertEqual(self.s.check(), "CHECKED")
        self.assertFalse(self.s.scratch)
        self.assertEqual(
            self.s.events, [("inspect", 500), ("dispose", 200), ("confirm", 200)]
        )
        self.assertEqual(self.s.check(), "DENIED")
        self.assertEqual(len(self.s.events), 3)

    def test_ordinary_entry_has_no_authority(self):
        for mode in ("preflight", "fixture", "observations"):
            with (
                patch("sys.argv", [SCRIPT, mode]),
                self.assertRaises(SystemExit) as exit_status,
            ):
                runpy.run_path(str(Path(lab.__file__)), run_name="__main__")
            self.assertEqual(exit_status.exception.code, 4)

    def test_missing_port_and_unapproved_purpose(self):
        self.assertEqual(lab.preflight(self.s.request(), None), "DENIED")
        self.s.profile = replace(self.s.profile, purpose="fixture")
        self.s.launch = replace(
            self.s.launch, digest=self.s.profile.digest(), purpose="fixture"
        )
        self.s.live = replace(self.s.live, launch=self.s.launch)
        self.assertEqual(self.s.check(), "DENIED")
        self.assertFalse(self.s.events)

    def test_missing_and_stale_approval_do_not_consume(self):
        for field, value in (
            ("issuer", "another"),
            ("channel", "elsewhere"),
            ("principal", "other"),
            ("operator", "foreign"),
            ("run", "other"),
            ("expires", 100),
        ):
            s = Supervisor()
            change: dict[str, Any] = {field: value}
            s.launch = replace(s.launch, **change)
            with self.subTest(field=field):
                self.assertEqual(s.check(), "DENIED")
                self.assertFalse(s.used)
                self.assertFalse(s.events)

    def test_wrong_worker_or_supply_does_not_inspect(self):
        for field in ("runner", "owner", "root"):
            s = Supervisor()
            s.inputs = replace(s.inputs, **{field: "replacement"})
            self.assertEqual(s.check(), "DENIED")
            self.assertFalse(s.used)
        s = Supervisor()
        s.live = replace(s.live, worker="unapproved")
        self.assertEqual(s.check(), "DENIED")
        self.assertFalse(s.events)

    def test_every_limit_is_required(self):
        for name in self.s.limits.__slots__:
            self.s.limits = replace(Supervisor().limits, **{name: 0})
            self.s.pin()
            with self.subTest(limit=name):
                self.assertEqual(self.s.check(), "DENIED")
                self.assertFalse(self.s.used)
        for invalid in (True, 2**63, -1, 1.5, None, 500):
            s = Supervisor()
            bad: Any = invalid
            s.limits = replace(s.limits, cleanup_ms=bad)
            s.pin()
            self.assertEqual(s.check(), "DENIED")
            self.assertFalse(s.events)
        self.s = Supervisor()
        self.s.limits = replace(self.s.limits, cleanup_ms=99)
        self.assertEqual(self.s.check(), "DENIED")
        self.assertFalse(self.s.used)

    def test_loader_runtime_and_protection_rejections(self):
        for field, value in (
            ("interpreter", "/env/bin/python"),
            ("flags", ("-S", "-B")),
            ("library", LIB),
            ("implementation", "binary"),
            ("version", 160015),
            ("version", 160016.0),
            ("protected_parents", False),
            ("independent_owner", False),
            ("read_only", False),
            ("root_mode", 0o700),
            ("stable", False),
            ("clean_loader", False),
            ("dependencies_verified", 1),
            ("storage_isolated", False),
            ("watchdog", False),
            ("connections", 1),
            ("clusters", 1),
            ("observed", 50),
            ("observed", 101),
        ):
            s = Supervisor()
            change: dict[str, Any] = {field: value}
            s.snapshot = replace(s.snapshot, **change)
            with self.subTest(field=field):
                self.assertEqual(s.check(), "DENIED")
                self.assertFalse(s.scratch)
                self.assertEqual(len(s.events), 3)

    def test_snapshot_scope_and_budget_substitution(self):
        for change in (
            {"inputs": replace(self.s.inputs, root="replacement")},
            {"inputs": replace(self.s.inputs, owner="replacement")},
            {"launch": replace(self.s.launch, nonce="other")},
            {"usage": replace(self.s.snapshot.usage, rss_bytes=1000001)},
            {"usage": replace(self.s.snapshot.usage, cpu_ms=True)},
        ):
            s = Supervisor()
            s.snapshot = replace(s.snapshot, **change)
            self.assertEqual(s.check(), "DENIED")
            self.assertFalse(s.scratch)

    def test_membership_is_exact_even_on_fresh_approval(self):
        original = self.s.inputs.members
        alias = next(m for m in original if m.name == LIB)
        for bad in (
            original[:-1],
            original + (file("extra"),),
            original + (original[0],),
            (original[1],) + original[1:],
            (file("native/../outside"),) + original[1:],
            tuple(
                file("native/replacement") if m.name.endswith("README.Debian.gz") else m
                for m in original
            ),
            tuple(
                file("native/replacement") if m.name.endswith("/initdb") else m
                for m in original
            ),
            (file("../outside"),) + original[1:],
            (replace(original[0], digest="bad"),) + original[1:],
            tuple(replace(m, target="../other") if m == alias else m for m in original),
        ):
            s = Supervisor()
            s.inputs = replace(s.inputs, members=bad)
            s.pin()
            s.snapshot = replace(s.snapshot, inputs=s.inputs, launch=s.launch)
            s.proof_record = replace(s.proof_record, launch=s.launch)
            self.assertEqual(s.check(), "DENIED")
            self.assertFalse(s.events)

    def test_independently_pinned_bytes_and_members(self):
        original = self.s.inputs.members
        for bad in (
            original[:-1],
            original + (file("unapproved"),),
            (replace(original[0], digest="b" * 64),) + original[1:],
        ):
            s = Supervisor()
            s.snapshot = replace(s.snapshot, inputs=replace(s.inputs, members=bad))
            self.assertEqual(s.check(), "DENIED")
            self.assertFalse(s.scratch)

    def test_disposal_uncertainty_overrides_success(self):
        for change in (
            {"remaining": 1},
            {"remaining": False},
            {"root": "wrong"},
            {"observer": "wrong"},
            {"launch": replace(self.s.launch, nonce="expired")},
        ):
            s = Supervisor()
            s.proof_record = replace(s.proof_record, **change)
            self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(s.check(), "DENIED")

    def test_interruption_during_inspection_disposes_owned_resources(self):
        class Interrupted(Supervisor):
            def inspect(self, *args):
                super().inspect(*args)
                raise InterruptedError("private")

        s = Interrupted()
        self.assertEqual(s.check(), "DENIED")
        self.assertFalse(s.scratch)
        self.assertEqual(len(s.events), 3)
        self.assertEqual(s.check(), "DENIED")

    def test_late_and_changed_decisions_cannot_release(self):
        class Changed(Supervisor):
            def inspect(self, *args):
                snap = super().inspect(*args)
                self.live = replace(self.live, policy_revision=9)
                return snap

        class Late(Supervisor):
            def inspect(self, *args):
                snap = super().inspect(*args)
                self.now = 500
                self.live = replace(self.live, observed=self.now)
                return replace(snap, observed=self.now)

        class Missing(Supervisor):
            def confirm_empty(self, *args):
                super().confirm_empty(*args)
                raise OSError("private")

        class Lost(Supervisor):
            def dispose(self, *args):
                super().dispose(*args)
                raise OSError("private")

        class Expired(Supervisor):
            def confirm_empty(self, *args):
                self.now = 601
                return super().confirm_empty(*args)

        for kind, status in (
            (Changed, "DENIED"),
            (Late, "DENIED"),
            (Expired, "CLEANUP_UNCONFIRMED"),
            (Missing, "CLEANUP_UNCONFIRMED"),
            (Lost, "CLEANUP_UNCONFIRMED"),
        ):
            s = kind()
            with self.subTest(kind=kind):
                self.assertEqual(s.check(), status)
                self.assertFalse(s.scratch)
                self.assertEqual(len(s.events), 3)

    def test_waiting_for_launch_does_not_renew_bootstrap(self):
        class Slow(Supervisor):
            def consume(self, launch):
                self.now = 500
                self.live = replace(self.live, observed=self.now)
                return super().consume(launch)

        s = Slow()
        self.assertEqual(s.check(), "DENIED")
        self.assertEqual(s.events, [("dispose", 600), ("confirm", 600)])
        self.assertTrue(s.available)

    def test_confirmation_wait_rechecks_policy_and_sample_age(self):
        class Withdrawn(Supervisor):
            def confirm_empty(self, *args):
                self.live = replace(self.live, credential_revision=9)
                return super().confirm_empty(*args)

        class Stale(Supervisor):
            def confirm_empty(self, *args):
                self.now += self.limits.freshness_ms
                self.live = replace(self.live, observed=self.now)
                return super().confirm_empty(*args)

        for kind in (Withdrawn, Stale):
            with self.subTest(kind=kind):
                self.assertEqual(kind().check(), "DENIED")

    def test_failed_disposal_clock_cannot_confirm_cleanup(self):
        class Reverse(Supervisor):
            def dispose(self, *args):
                super().dispose(*args)
                self.now = 140

            def confirm_empty(self, *args):
                self.now = 125
                return super().confirm_empty(*args)

        self.assertEqual(Reverse().check(), "CLEANUP_UNCONFIRMED")

    def test_near_stale_snapshot_and_decision(self):
        self.s.snapshot = replace(self.s.snapshot, observed=99)
        self.assertEqual(self.s.check(), "DENIED")
        s = Supervisor()
        s.live = replace(s.live, observed=50)
        self.assertEqual(s.check(), "DENIED")
        self.assertFalse(s.events)

    def test_self_observed_disposal_rejected_before_inspection(self):
        s = self.s
        s.profile = replace(s.profile, disposal_owner=s.inputs.runner)
        s.launch = replace(s.launch, digest=s.profile.digest())
        s.live = replace(s.live, launch=s.launch)
        s.snapshot = replace(s.snapshot, launch=s.launch)
        s.proof_record = replace(
            s.proof_record, launch=s.launch, observer=s.inputs.runner
        )
        self.assertEqual(s.check(), "DENIED")
        self.assertFalse(s.events)

    def test_new_nonce_does_not_clear_unconfirmed_disposal(self):
        s = self.s
        s.proof_record = replace(s.proof_record, remaining=1)
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        s.launch = replace(s.launch, nonce="next")
        s.live = replace(s.live, launch=s.launch)
        s.snapshot = replace(s.snapshot, launch=s.launch)
        s.proof_record = replace(s.proof_record, launch=s.launch, remaining=0)
        self.assertEqual(s.check(), "DENIED")
        self.assertEqual(len(s.events), 3)

    def test_clock_rollback_between_outer_and_inner_checks(self):
        class Rewind(Supervisor):
            times = iter((100, 120, 120, 120, 100))

            def clock(self):
                self.now = next(self.times, 120)
                return self.now

        s = Rewind()
        self.assertEqual(s.check(), "DENIED")
        self.assertTrue(s.used)
        self.assertEqual(s.events, [("dispose", 220), ("confirm", 220)])

    def test_disposal_budget_runs_from_cleanup_start(self):
        class Slow(Supervisor):
            def dispose(self, *args):
                super().dispose(*args)
                self.now += 101

        s = Slow()
        s.limits = replace(s.limits, freshness_ms=200)
        s.pin()
        s.snapshot = replace(s.snapshot, launch=s.launch)
        s.proof_record = replace(s.proof_record, launch=s.launch)
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")

    def test_release_failure_stays_quarantined(self):
        class Broken(Supervisor):
            def release(self, *args):
                return False

        self.assertEqual(Broken().check(), "CLEANUP_UNCONFIRMED")

    def test_lost_reservation_does_not_guess_ownership(self):
        class Lost(Supervisor):
            def reserve(self, *args):
                super().reserve(*args)
                raise OSError("lost")

        s = Lost()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        self.assertFalse(s.available)
        self.assertFalse(s.events)

    def test_interruption_cleans_only_temporary_owned_marker(self):
        class Workspace(Supervisor):
            def inspect(self, *args):
                result = super().inspect(*args)
                marker.write_bytes(b"synthetic")
                if interrupt:
                    raise InterruptedError
                return result

            def dispose(self, *args):
                super().dispose(*args)
                marker.unlink()

            def confirm_empty(self, *args):
                result = super().confirm_empty(*args)
                return replace(result, remaining=len(list(work.iterdir())))

        with TemporaryDirectory() as root:
            work = Path(root) / "owned"
            work.mkdir()
            other = Path(root) / "other"
            other.write_bytes(b"untouched")
            marker = work / "marker"
            for interrupt in (False, True):
                s = Workspace()
                self.assertEqual(s.check(), "DENIED" if interrupt else "CHECKED")
                self.assertTrue(s.available)
                self.assertFalse(list(work.iterdir()))
                self.assertEqual(other.read_bytes(), b"untouched")
        self.assertFalse(Path(root).exists())

    def test_wait_for_current_cannot_consume_after_cutoff(self):
        class Slow(Supervisor):
            def reserve(self, *args):
                self.events.append("late")
                return super().reserve(*args)

            def current(self):
                self.now = 500
                return replace(self.live, observed=self.now)

        s = Slow()
        self.assertEqual(s.check(), "DENIED")
        self.assertFalse(s.used)
        self.assertFalse(s.events)

    def test_ambiguous_release_after_effect_quarantines_root(self):
        class Lost(Supervisor):
            def release(self, *args):
                super().release(*args)
                if late:
                    self.now = 201
                    return True
                raise OSError("private")

        for late in (False, True):
            s = Lost()
            with self.subTest(late=late):
                self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
                self.assertFalse(s.available)

    def test_uncertain_quarantine_never_reports_success_or_leaks(self):
        class Failed(Supervisor):
            def release(self, *args):
                raise OSError("private")

            def quarantine(self, *args):
                raise RuntimeError("private")

        s = Failed()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        self.assertFalse(s.available)

    def test_each_usage_meter_honors_its_limit(self):
        for meter in self.s.snapshot.usage.__slots__:
            limit = getattr(self.s.limits, meter)
            for value, expected in ((limit, "CHECKED"), (limit + 1, "DENIED")):
                s = Supervisor()
                s.snapshot = replace(
                    s.snapshot, usage=replace(s.snapshot.usage, **{meter: value})
                )
                with self.subTest(meter=meter, value=value):
                    self.assertEqual(s.check(), expected)
                    self.assertFalse(s.scratch)

    def test_lost_release_and_quarantine_fence_same_supervisor(self):
        class Broken(Supervisor):
            def release(self, *args):
                super().release(*args)
                raise OSError("lost")

            def quarantine(self, *args):
                raise RuntimeError("private")

        s = Broken()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        s.launch = replace(s.launch, nonce="fresh")
        s.live = replace(s.live, launch=s.launch)
        s.snapshot = replace(s.snapshot, launch=s.launch)
        s.proof_record = replace(s.proof_record, launch=s.launch)
        self.assertEqual(s.check(), "DENIED")
        self.assertEqual(len(s.events), 3)

    def test_successful_disposal_permits_independently_approved_rerun(self):
        s = self.s
        self.assertEqual(s.check(), "CHECKED")
        s.launch = replace(s.launch, nonce="another")
        s.live = replace(s.live, launch=s.launch)
        s.snapshot = replace(s.snapshot, launch=s.launch, clean_loader=False)
        s.proof_record = replace(s.proof_record, launch=s.launch)
        self.assertEqual(s.check(), "DENIED")
        self.assertEqual(len(s.events), 6)

    def test_member_cannot_be_an_ancestor_even_if_repinned(self):
        for name in ("native/usr", LIB + "/child"):
            s = Supervisor()
            s.inputs = replace(s.inputs, members=(file(name),) + s.inputs.members[1:])
            s.pin()
            s.snapshot = replace(s.snapshot, inputs=s.inputs, launch=s.launch)
            s.proof_record = replace(s.proof_record, launch=s.launch)
            with self.subTest(kind=name):
                self.assertEqual(s.check(), "DENIED")
                self.assertFalse(s.events)
                self.assertFalse(s.used)

    def test_silent_cleanup_failure_reports_actual_occupancy(self):
        class NoOp(Supervisor):
            def dispose(self, *args):
                pass

        s = NoOp()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(s.proof_record.remaining, 1)
        self.assertFalse(s.available)
        self.assertEqual(reopen(s, "later").check(), "DENIED")

    def test_a_precomputed_empty_proof_cannot_release_an_occupied_root(self):
        class Stale(Supervisor):
            def dispose(self, *args):
                self.now += 1

            def confirm_empty(self, *args):
                return self.proof_record

        s = Stale()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        self.assertFalse(s.available)
        self.assertEqual(s.scratch, {s.launch})

    def test_independent_challenge_and_observation_time(self):
        class Untrusted(Supervisor):
            def confirm_empty(self, *args):
                proof = super().confirm_empty(*args)
                self.proof_record = replace(proof, **altered)
                return self.proof_record

        for altered in ({"observed": 99}, {"observed": 101}, {"challenge": object()}):
            s = Untrusted()
            with self.subTest(field=next(iter(altered))):
                self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
                self.assertFalse(s.available)

    def test_mismatched_root_gate_cannot_reserve(self):
        self.s.gate = lab.RootGate("other")
        self.assertEqual(self.s.check(), "DENIED")
        self.assertFalse(self.s.events)
        self.assertFalse(self.s.used)

    def test_ack_loss_blocks_a_competing_and_a_reconstructed_supervisor(self):
        attempts = []

        class Lost(Supervisor):
            def release(self, *args):
                super().release(*args)
                attempts.append(reopen(self, "racing").check())
                raise OSError("private")

            def quarantine(self, *args):
                raise OSError("private")

        s = Lost()
        self.assertEqual(s.check(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(attempts, ["DENIED"])
        other = reopen(s, "later")
        self.assertEqual(other.check(), "DENIED")
        self.assertFalse(other.events)

    def test_owner_interruption_preserves_the_guard(self):
        class Stopped(Supervisor):
            def release(self, *args):
                super().release(*args)
                raise KeyboardInterrupt

        s = Stopped()
        with self.assertRaises(KeyboardInterrupt):
            s.check()
        other = reopen(s, "later")
        self.assertEqual(other.check(), "DENIED")
        self.assertFalse(other.events)

    def test_ordinary_proven_disposal_allows_new_admission(self):
        self.assertEqual(self.s.check(), "CHECKED")
        self.assertEqual(reopen(self.s, self.s.launch.nonce).check(), "DENIED")
        self.assertEqual(reopen(self.s, "new").check(), "CHECKED")


def reopen(previous, nonce):
    s = Supervisor()
    s.gate = previous.gate
    s.used = previous.used
    s.launch = replace(s.launch, nonce=nonce)
    s.live = replace(s.live, launch=s.launch)
    s.snapshot = replace(s.snapshot, launch=s.launch)
    s.proof_record = replace(s.proof_record, launch=s.launch)
    return s
