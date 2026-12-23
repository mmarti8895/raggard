"""Inert authority vectors. No external services or database clients."""

from dataclasses import replace
from typing import Any
from unittest import TestCase

from nexus import postgres_authority as pg

RIGHTS = (
    "test",
    "discover",
    "scan",
    "key",
    "sample",
    "read",
    "index",
    "display",
    "count",
    "compare",
)
PROFILE = pg.Profile(
    alias="lab-export",
    run="trial",
    issuer="owner",
    operator="operator",
    principal="subject",
    tenant="red",
    project="lab",
    node="notes",
    purpose="evaluate",
    destination="socket-a",
    role="reader-red",
    credential="ref-a",
    policy_revision=7,
    credential_revision=3,
    mapping_revision=1,
    projection="notes",
    definition="a" * 64,
    runtime="b" * 64,
    limits="c" * 64,
    disposal_owner="observer",
    rights=RIGHTS,
    lifetime_ms=900000,
    freshness_ms=20000,
)
LAUNCH = pg.Launch(
    PROFILE.digest(),
    "owner",
    "operator",
    "subject",
    "red",
    "trial",
    "evaluate",
    "channel",
    "nonce",
    1000000,
)


class Lab:
    def __init__(self) -> None:
        self.now = 100
        self.used: set[str] = set()
        self.live = pg.Decision(
            LAUNCH, PROFILE.runtime, 7, 3, 1, RIGHTS, 100, "worker-a"
        )

    def commit(self, event):
        raise AssertionError

    def outcome(self, event):
        raise AssertionError

    def proof(self, turn, worker, stage):
        raise AssertionError

    def current(self):
        return self.live

    def consume(self, launch):
        if launch.nonce in self.used:
            return False
        self.used.add(launch.nonce)
        return True

    def clock(self):
        return self.now

    def open(self, profile=PROFILE, launch=LAUNCH, alias="lab-export", confirmed=True):
        return pg.Authority((profile,), alias, launch, confirmed, self)


class BindingTests(TestCase):
    def test_same_digest_foreign_tenant_refused_before_consumption(self):
        lab = Lab()
        with self.assertRaises(pg.Denied):
            lab.live = replace(lab.live, launch=replace(LAUNCH, tenant="blue"))
            lab.open(launch=lab.live.launch)
        self.assertFalse(lab.used)
        lab.live = replace(lab.live, launch=LAUNCH)
        session = lab.open()
        self.assertEqual(session.profile, PROFILE)
        self.assertEqual(session.expires, 900100)
        with self.assertRaises(pg.Denied):
            lab.open()

    def test_only_one_confirmed_independently_bound_launch(self):
        lab = Lab()
        for field in (
            "issuer",
            "operator",
            "principal",
            "tenant",
            "run",
            "purpose",
            "channel",
            "nonce",
            "digest",
        ):
            with self.subTest(field=field), self.assertRaises(pg.Denied):
                change: dict[str, Any] = {field: "other"}
                lab.open(launch=replace(LAUNCH, **change))
        for alias, confirmed in (
            ("wrong", True),
            ("lab-export", False),
            ("lab-export", 1),
        ):
            with self.assertRaises(pg.Denied):
                lab.open(alias=alias, confirmed=confirmed)
        with self.assertRaises(pg.Denied):
            pg.Authority((PROFILE, PROFILE), PROFILE.alias, LAUNCH, True, lab)
        lab.live = replace(lab.live, launch=replace(LAUNCH, channel="elsewhere"))
        with self.assertRaises(pg.Denied):
            lab.open()
        self.assertFalse(lab.used)

    def test_even_a_pinned_manifest_must_be_well_formed(self):
        for values in (
            {"alias": "file:///bad"},
            {"node": ""},
            {"policy_revision": True},
            {"credential_revision": 0},
            {"runtime": "invalid"},
            {"freshness_ms": 0},
            {"lifetime_ms": 900001},
            {"rights": ("test", "test")},
            {"rights": ("admin",)},
            {"rights": ()},
            {"projection": "unknown"},
            {"rights": ["test"]},
        ):
            profile = replace(PROFILE, **values)
            lab = Lab()
            with self.subTest(values=values), self.assertRaises(pg.Denied):
                lab.open(profile=profile, alias=profile.alias)
        with self.assertRaises(AttributeError):
            field = "tenant"
            setattr(PROFILE, field, "blue")
        with self.assertRaises(pg.Denied):
            Lab().open(profile=replace(PROFILE, destination="substituted"))

    def test_freshness_and_revision_loss_fence_the_session(self):
        for change in (
            {"policy_revision": 8},
            {"credential_revision": 4},
            {"mapping_revision": True},
            {"runtime": "d" * 64},
            {"observed": 101},
            {"observed": -1},
            {"rights": ("admin",)},
            {"rights": ()},
            {"worker": "worker-b"},
        ):
            lab = Lab()
            auth = lab.open()
            old = lab.live
            lab.live = replace(old, **change)
            with self.subTest(change=change), self.assertRaises(pg.Denied):
                auth.check(("read",), "worker-a")
            lab.live = old
            with self.assertRaises(pg.Denied):
                auth.check(("read",), "worker-a")
        for now in (99, 20100, 900100, True):
            lab = Lab()
            auth = lab.open()
            lab.now = now
            with self.assertRaises(pg.Denied):
                auth.check(("read",), "worker-a")

    def test_ceiling_is_independent_of_current_rights(self):
        for rights in (("scan",), RIGHTS):
            lab = Lab()
            lab.live = replace(lab.live, rights=rights)
            auth = lab.open()
            auth.check(("scan",), "worker-a")
            with self.assertRaises(pg.Denied):
                auth.check(
                    ("scan", "sample") if len(rights) == 1 else ("sql",), "worker-a"
                )
        lab = Lab()
        narrowed = replace(PROFILE, rights=("test",))
        launch = replace(LAUNCH, digest=narrowed.digest())
        lab.live = replace(lab.live, launch=launch)
        with self.assertRaises(pg.Denied):
            lab.open(narrowed, launch)

    def test_missing_proof_and_expiry_during_consume(self):
        for launch in (
            replace(LAUNCH, expires=100),
            replace(LAUNCH, nonce=""),
            replace(LAUNCH, expires=True),
        ):
            lab = Lab()
            lab.live = replace(lab.live, launch=launch)
            with self.assertRaises(pg.Denied):
                lab.open(launch=launch)

        class Slow(Lab):
            def consume(self, launch):
                self.now = 901000
                return True

        with self.assertRaises(pg.Denied):
            Slow().open()

        class Down(Lab):
            def current(self):
                raise OSError("sensitive")

        with self.assertRaisesRegex(pg.Denied, "^DENIED$"):
            Down().open()

    def test_decision_cannot_regress_or_silently_expand(self):
        lab = Lab()
        lab.live = replace(lab.live, rights=("read",))
        bad_expiry: Any = 1000000.0
        for changed in (
            replace(lab.live, observed=99),
            replace(lab.live, launch=replace(LAUNCH, expires=bad_expiry)),
            replace(lab.live, rights=("read", "count")),
        ):
            lab = Lab()
            lab.live = replace(lab.live, rights=("read",))
            auth = lab.open()
            lab.live = changed
            with self.assertRaises(pg.Denied):
                auth.check(("read",), "worker-a")

        class Lost(Lab):
            def consume(self, launch):
                raise OSError("private")

        with self.assertRaisesRegex(pg.Denied, "^DENIED$"):
            Lost().open()


class Store(Lab):
    def __init__(self):
        super().__init__()
        self.log = []
        self.audit = []
        self.meter = set()
        self.revision = 0
        self.fail = ""
        self.hook = lambda: None
        self.proofs = True

    def commit(self, event):
        if self.fail == "rotate":
            self.live = replace(self.live, credential_revision=4)
        if (
            self.fail == "audit"
            or self.now >= event.turn.deadline
            or self.live.launch != event.turn.launch
            or self.live.credential_revision != PROFILE.credential_revision
            or self.live.mapping_revision != PROFILE.mapping_revision
            or self.live.policy_revision != PROFILE.policy_revision
            or self.now - self.live.observed >= PROFILE.freshness_ms
            or not set(event.turn.rights).issubset(self.live.rights)
            or event.generation != self.revision
            or event in self.log
        ):
            raise OSError("private")
        charged = self.meter.union(event.samples)
        if len(charged) > 3:
            raise OSError("meter")
        self.audit.append(
            (
                len(self.log),
                event.turn.action,
                event.phase,
                event.recipient,
                event.generation,
            )
        )
        self.log.append(event)
        self.meter = charged
        if event.phase in ("publish", "retire"):
            self.revision += 1
        self.hook()
        if self.fail == "lost":
            raise OSError("private")
        if self.fail == "forged":
            return pg.Receipt(replace(event, recipient="other"))
        return pg.Receipt(event)

    def outcome(self, event):
        return event in self.log

    def proof(self, turn, worker, stage):
        return self.proofs


class AdmissionTests(TestCase):
    def setUp(self):
        self.lab = Store()
        self.auth = self.lab.open()
        self.received = []

    def step(self, turn, phase, recipient, **options):
        permit = self.auth.admit(
            turn, phase, recipient, self.lab.live.worker, **options
        )
        self.auth.send(permit, recipient, self.received.append)
        return permit

    def test_revoke_after_commit_before_delivery(self):
        turn = self.auth.begin("start", "preview", "worker-a", "snap")
        permit = self.auth.admit(turn, "credential", "reader", "worker-a")
        self.assertEqual(len(self.lab.log), 1)
        self.auth.withdraw()
        with self.assertRaises(pg.Denied):
            self.auth.send(permit, "reader", self.received.append)
        self.assertFalse(self.received)
        self.assertEqual(self.auth.status, "WITHDRAWN")
        self.assertEqual(self.lab.log[-1].phase, "retire")

    def observe(self, t, samples=()):
        self.step(t, "credential", "reader")
        self.step(t, "scan", "reader")
        self.step(t, "result", "parent", observed=t.snapshot, samples=samples)
        self.step(t, "accept", "controller")

    def preview(self, key="review", action="preview", samples=(), **kw):
        t = self.auth.begin(key, action, self.lab.live.worker, "snap", **kw)
        self.observe(t, samples)
        self.step(t, "release", "browser")

    def publish(self):
        self.preview()
        t = self.auth.begin("publish", "approve", "worker-a", "snap")
        self.observe(t)
        self.lab.live = replace(self.lab.live, worker="worker-b")
        self.observe(t)
        return t

    def test_fault_during_wait_or_final_delivery(self):
        for gap in ("during", "cancel", "worker", "policy", "expiry", "retire"):
            self.setUp()
            t = self.auth.begin("x", "preview", "worker-a", "snap")
            if gap == "during":
                self.lab.hook = self.auth.revoke
            if gap == "cancel":
                self.lab.hook = self.auth.cancel
            with self.subTest(gap=gap), self.assertRaises(pg.Denied):
                permit = self.auth.admit(t, "credential", "reader", "worker-a")
                if gap == "worker":
                    self.lab.live = replace(self.lab.live, worker="worker-b")
                if gap == "policy":
                    self.lab.live = replace(self.lab.live, policy_revision=8)
                if gap == "expiry":
                    self.lab.now += 8000
                if gap == "retire":
                    self.auth.withdraw()
                self.auth.send(permit, "reader", self.received.append)
            self.assertFalse(self.received)

    def test_forgery_reorder_and_replay(self):
        t = self.auth.begin("x", "preview", "worker-a", "snap")
        for phase, target in (("release", "browser"), ("credential", "browser")):
            with self.assertRaises(pg.Denied):
                self.auth.admit(t, phase, target, "worker-a")
        permit = self.auth.admit(t, "credential", "reader", "worker-a")
        for p, target in ((replace(permit), "reader"), (permit, "browser")):
            with self.assertRaises(pg.Denied):
                self.auth.send(p, target, self.received.append)
        self.auth.send(permit, "reader", self.received.append)
        with self.assertRaises(pg.Denied):
            self.auth.send(permit, "reader", self.received.append)
        self.assertEqual(len(self.received), 1)
        self.assertEqual(len(self.lab.log), 1)

    def test_sample_meter_crosses_reviews_and_workers(self):
        self.preview(samples=("one", "two"))
        self.lab.live = replace(self.lab.live, worker="worker-b")
        self.preview("next", "page", ("two", "three"))
        self.assertEqual(self.lab.meter, {"one", "two", "three"})
        for i, sample in enumerate(
            (("four",), ("one", "two", "three"), ("one", "one"), ("bad!",))
        ):
            with self.assertRaises(pg.Denied):
                self.preview("try" + str(i), samples=sample)
            self.auth.cancel()
            self.auth.finish_cancel()
        self.assertEqual(self.lab.meter, {"one", "two", "three"})
        self.assertEqual(sum(e.phase == "release" for e in self.lab.log), 2)

    def test_no_scan_total_or_comparison_by_implication(self):
        for right, kwargs in (
            ("scan", {}),
            ("count", {"total": True}),
            ("compare", {"compare": True}),
        ):
            lab = Store()
            lab.live = replace(lab.live, rights=tuple(r for r in RIGHTS if r != right))
            with self.assertRaises(pg.Denied):
                lab.open().begin("start", "preview", "worker-a", "snap", **kwargs)
            self.assertFalse(lab.log)

    def test_review_publish_and_snapshot_bound_reads(self):
        t = self.publish()
        self.assertEqual(self.lab.revision, 0)
        self.step(t, "publish", "controller")
        self.step(t, "release", "browser")
        self.assertEqual(self.auth.generation, 1)
        self.assertEqual(self.lab.revision, 1)
        for action in ("search", "cite", "count", "refresh"):
            with self.assertRaises(pg.Denied):
                self.auth.begin("wrong", action, "worker-b", "stale")
        read = self.auth.begin("read", "count", "worker-b", "snap")
        self.assertIn("count", read.rights)
        self.observe(read)
        with self.assertRaises(pg.Denied):
            self.auth.admit(read, "release", "browser", "worker-b")
        self.lab.live = replace(self.lab.live, worker="worker-c")
        self.observe(read)
        self.step(read, "release", "browser")
        self.assertEqual(self.auth.status, "READY")
        self.assertEqual(
            [e for e in self.received if e.turn is read], self.lab.log[-9:]
        )

    def test_commit_failure_conflict_and_lost_ack_never_replay(self):
        for fault in ("audit", "conflict", "lost", "forged"):
            self.setUp()
            t = self.publish()
            if fault == "conflict":
                self.lab.revision += 1
            self.lab.fail = fault
            with self.assertRaisesRegex(pg.Denied, "^DENIED$"):
                self.step(t, "publish", "controller")
            self.assertEqual(self.auth.status, "UNCONFIRMED")
            self.assertEqual(self.auth.reconcile(), fault in ("lost", "forged"))
            with self.assertRaises(pg.Denied):
                self.step(t, "publish", "controller")
            self.assertFalse(any(e.phase == "publish" for e in self.received))
            self.assertLessEqual(sum(e.phase == "publish" for e in self.lab.log), 1)
            with self.assertRaises(pg.Denied):
                self.auth.begin("new", "test", "worker-b")

    def test_ambiguous_sample_charged_without_release(self):
        t = self.auth.begin("x", "preview", "worker-a", "snap")
        self.step(t, "credential", "reader")
        self.step(t, "scan", "reader")
        self.lab.fail = "lost"
        with self.assertRaises(pg.Denied):
            self.step(t, "result", "parent", observed="snap", samples=("one",))
        self.assertEqual(self.lab.meter, {"one"})
        self.assertEqual(len(self.received), 2)
        self.assertTrue(self.auth.reconcile())

    def test_cancel_quarantine_and_manual_retry(self):
        for proof in (True, False):
            self.setUp()
            t = self.auth.begin("x", "preview", "worker-a", "snap")
            old = self.auth.admit(t, "credential", "reader", "worker-a")
            self.auth.cancel()
            self.lab.proofs = proof
            with self.assertRaises(pg.Denied):
                self.auth.begin("retry", "preview", "worker-a", "snap")
            self.auth.finish_cancel()
            with self.assertRaises(pg.Denied):
                self.auth.send(old, "reader", self.received.append)
            with self.assertRaises(pg.Denied):
                self.auth.begin("x", "preview", "worker-a", "snap")
            if proof:
                self.assertEqual(self.auth.status, "CANCELLED")
                self.preview("retry")
            else:
                self.assertEqual(self.auth.status, "CLEANUP_UNCONFIRMED")
                with self.assertRaises(pg.Denied):
                    self.preview("retry")

    def test_retirement_does_not_depend_on_audit(self):
        self.lab.fail = "lost"
        self.auth.withdraw()
        self.auth.withdraw()
        self.assertEqual(self.auth.status, "WITHDRAWAL_UNCONFIRMED")
        self.assertTrue(self.auth.reconcile())
        self.assertEqual(len(self.lab.log), 1)
        with self.assertRaises(pg.Denied):
            self.auth.begin("again", "test", "worker-a")

    def test_result_requires_proof_and_bound_snapshot(self):
        for proof, observed in ((False, "snap"), (True, "other")):
            self.setUp()
            t = self.auth.begin("x", "preview", "worker-a", "snap")
            self.step(t, "credential", "reader")
            self.step(t, "scan", "reader")
            self.lab.proofs = proof
            with self.assertRaises(pg.Denied):
                self.step(t, "result", "parent", observed=observed)
            self.assertEqual(len(self.lab.log), 2)

    def test_registry_and_denials_are_finite(self):
        for i in range(64):
            t = self.auth.begin("id" + str(i), "test", "worker-a")
            self.observe(t)
            self.step(t, "release", "browser")
        for _ in range(200):
            with self.assertRaises(pg.Denied):
                self.auth.begin("overflow", "discover", "worker-a")
        self.assertEqual(self.auth.denials, 64)

    def test_cancel_committed_publication_quarantines_until_reconciliation(self):
        t = self.publish()
        self.auth.admit(t, "publish", "controller", "worker-b")
        self.auth.cancel()
        self.assertEqual(self.auth.status, "UNCONFIRMED")
        self.assertTrue(self.auth.reconcile())
        with self.assertRaises(pg.Denied):
            self.auth.finish_cancel()

    def test_no_late_cleanup_or_unproved_retirement(self):
        t = self.auth.begin("job", "test", "worker-a")
        self.auth.cancel()
        self.lab.now = t.deadline + 1001
        self.auth.finish_cancel()
        self.assertEqual(self.auth.status, "CLEANUP_UNCONFIRMED")

    def test_withdrawal_needs_proof(self):
        self.auth.begin("job", "test", "worker-a")
        self.lab.proofs = False
        self.auth.withdraw()
        self.assertEqual(self.auth.status, "CLEANUP_UNCONFIRMED")

    def test_refresh_binds_new_review_and_prior_snapshot(self):
        t = self.publish()
        self.step(t, "publish", "controller")
        self.step(t, "release", "browser")
        r = self.auth.begin(
            "replace", "refresh", "worker-b", "next", previous="snap", compare=True
        )
        self.assertIn("compare", r.rights)
        self.observe(r)
        self.step(r, "release", "browser")
        with self.assertRaises(pg.Denied):
            self.auth.begin("stale", "approve", "worker-b", "snap")
        self.auth.begin("accept", "approve", "worker-b", "next")

    def test_lost_sink_and_observer_failure(self):
        def lost(*args):
            raise OSError("private")

        with self.assertRaises(pg.Denied):
            self.auth.reconcile()
        with self.assertRaises(pg.Denied):
            self.auth.finish_cancel()
        t = self.auth.begin("job", "test", "worker-a")
        p = self.auth.admit(t, "credential", "reader", "worker-a")
        with self.assertRaises(pg.Denied):
            self.auth.send(p, "reader", lost)
        self.assertEqual(self.auth.status, "UNCONFIRMED")

        class Missing(Store):
            def proof(self, *args):
                return lost()

        auth = Missing().open()
        auth.begin("job", "test", "worker-a")
        auth.cancel()
        auth.finish_cancel()
        self.assertEqual(auth.status, "CLEANUP_UNCONFIRMED")

    def test_callback_interruption_cannot_advance_to_browser(self):
        def broken(event):
            raise RuntimeError("private")

        t = self.auth.begin("job", "test", "worker-a")
        p = self.auth.admit(t, "credential", "reader", "worker-a")
        with self.assertRaises(pg.Denied):
            self.auth.send(p, "reader", broken)
        with self.assertRaises(pg.Denied):
            self.step(t, "scan", "reader")

    def test_invalid_observation_cannot_be_resubmitted(self):
        t = self.auth.begin("job", "preview", "worker-a", "snap")
        self.step(t, "credential", "reader")
        self.step(t, "scan", "reader")
        for value in ("other", "snap"):
            with self.assertRaises(pg.Denied):
                self.step(t, "result", "parent", observed=value)

    def test_drift_at_commit_is_atomic_and_audit_is_redacted(self):
        t = self.auth.begin("job", "preview", "worker-a", "snap")
        self.lab.fail = "rotate"
        with self.assertRaises(pg.Denied):
            self.step(t, "credential", "reader")
        self.assertFalse(self.lab.log)
        self.assertFalse(self.lab.audit)
        self.setUp()
        self.preview(samples=("private",))
        self.assertEqual(len(self.lab.audit), len(self.lab.log))
        for token in ("private", PROFILE.principal, PROFILE.credential, LAUNCH.nonce):
            self.assertNotIn(token, str(self.lab.audit))

    def test_cancel_during_publish_commit(self):
        t = self.publish()
        self.lab.hook = self.auth.cancel
        with self.assertRaises(pg.Denied):
            self.step(t, "publish", "controller")
        self.assertEqual(self.auth.status, "UNCONFIRMED")
        self.assertTrue(self.auth.reconcile())

    def test_delayed_proof_blocks_retry(self):
        class Slow(Store):
            def proof(self, *args):
                self.now += 9001
                return True

        auth = Slow().open()
        auth.begin("job", "test", "worker-a")
        auth.cancel()
        auth.finish_cancel()
        self.assertEqual(auth.status, "CLEANUP_UNCONFIRMED")

    def test_tombstone_and_matching_cancellation(self):
        self.auth.cancel("later")
        with self.assertRaises(pg.Denied):
            self.auth.begin("later", "test", "worker-a")
        self.auth.begin("current", "test", "worker-a")
        self.auth.cancel("different")
        self.assertEqual(self.auth.status, "ACTIVE")
        self.auth.cancel("current")
        self.assertEqual(self.auth.status, "DRAINING")

    def test_missing_clock_is_terminal(self):
        class Clock(Store):
            broken = False

            def clock(self):
                if self.broken:
                    raise OSError("private")
                return self.now

        for cleanup in (False, True):
            lab = Clock()
            auth = lab.open()
            if cleanup:
                auth.begin("job", "test", "worker-a")
                auth.cancel()
            lab.broken = True
            if cleanup:
                auth.finish_cancel()
                self.assertEqual(auth.status, "CLEANUP_UNCONFIRMED")
            else:
                with self.assertRaises(pg.Denied):
                    auth.begin("job", "test", "worker-a")
            lab.broken = False
            with self.assertRaises(pg.Denied):
                auth.begin("again", "test", "worker-a")

    def test_policy_rechecked_at_all_recipient_boundaries(self):
        for phase in ("credential", "scan", "result", "accept", "release"):
            self.setUp()
            t = self.auth.begin("job", "test", "worker-a")
            for step, recipient in (
                ("credential", "reader"),
                ("scan", "reader"),
                ("result", "parent"),
                ("accept", "controller"),
                ("release", "browser"),
            ):
                if step == phase:
                    permit = self.auth.admit(t, step, recipient, "worker-a")
                    self.lab.live = replace(self.lab.live, credential_revision=5)
                    with self.assertRaises(pg.Denied):
                        self.auth.send(permit, recipient, self.received.append)
                    self.assertFalse(any(e.phase == phase for e in self.received))
                    self.assertEqual(self.auth.status, "DENIED")
                    break
                self.step(t, step, recipient)

    def test_withdraw_during_disposal_or_lookup_wins(self):
        class Interrupt(Store):
            trigger = ""

            def current(inner):
                if inner.trigger == "lookup":
                    self.auth.withdraw()
                return inner.live

            def proof(inner, *args):
                if inner.trigger == "proof":
                    inner.trigger = ""
                    self.auth.withdraw()
                return True

        for where in ("lookup", "proof"):
            lab = Interrupt()
            self.auth = lab.open()
            t = self.auth.begin("job", "test", "worker-a")
            self.step(t, "credential", "reader")
            self.step(t, "scan", "reader")
            lab.trigger = where
            with self.assertRaises(pg.Denied):
                self.step(t, "result", "parent")
            self.assertEqual(self.auth.status, "WITHDRAWN")

    def test_read_deadline_includes_final_wait(self):
        t = self.publish()
        self.step(t, "publish", "controller")
        self.step(t, "release", "browser")
        r = self.auth.begin("query", "search", "worker-b", "snap")
        self.assertEqual(r.deadline - self.lab.now, 4000)
        self.lab.now += 3999
        p = self.auth.admit(r, "credential", "reader", "worker-b")
        self.lab.now += 1
        with self.assertRaises(pg.Denied):
            self.auth.send(p, "reader", self.received.append)

    def test_unexpected_sink_failure_cannot_advance(self):
        def broken(event):
            raise KeyError("private")

        t = self.auth.begin("job", "test", "worker-a")
        p = self.auth.admit(t, "credential", "reader", "worker-a")
        with self.assertRaises(pg.Denied):
            self.auth.send(p, "reader", broken)
        self.assertEqual(self.auth.status, "UNCONFIRMED")

    def test_disposal_clock_cannot_roll_back(self):
        class Rewind(Store):
            def proof(self, *args):
                self.now = 400
                return True

        lab = Rewind()
        auth = lab.open()
        auth.begin("job", "test", "worker-a")
        auth.cancel()
        lab.now = 500
        auth.finish_cancel()
        self.assertEqual(auth.status, "CLEANUP_UNCONFIRMED")

    def test_cancel_during_initial_clock_read(self):
        class Early(Store):
            interrupt = False

            def clock(self):
                if self.interrupt:
                    self.interrupt = False
                    auth.cancel("job")
                return self.now

        lab = Early()
        auth = lab.open()
        lab.interrupt = True
        with self.assertRaises(pg.Denied):
            auth.begin("job", "test", "worker-a")
        self.assertFalse(lab.log)

    def test_reconciliation_rejects_invalid_or_missing_answer(self):
        class DriverFailure(Exception):
            pass

        class Uncertain(Store):
            def outcome(self, event):
                if self.fail == "custom":
                    raise DriverFailure("private")
                if self.fail == "invalid":
                    return 1
                raise OSError("private")

        lab = Uncertain()
        auth = lab.open()
        lab.fail = "lost"
        auth.withdraw()
        for failure in ("invalid", "down", "custom"):
            lab.fail = failure
            with (
                self.subTest(failure=failure),
                self.assertRaisesRegex(pg.Denied, "^DENIED$"),
            ):
                auth.reconcile()
            self.assertEqual(auth.status, "WITHDRAWAL_UNCONFIRMED")
            self.assertEqual(len(lab.log), 1)

    def test_unclassified_port_failure_is_terminal(self):
        class Interrupted(Exception):
            pass

        def broken(event):
            raise Interrupted("sensitive")

        t = self.auth.begin("job", "test", "worker-a")
        p = self.auth.admit(t, "credential", "reader", "worker-a")
        with self.assertRaisesRegex(pg.Denied, "^DENIED$"):
            self.auth.send(p, "reader", broken)
        with self.assertRaises(pg.Denied):
            self.step(t, "scan", "reader")


ONE = b"SELECT record_id, note FROM reporting.public_notes ORDER BY record_id ASC LIMIT %s"
TWO = b"SELECT record_id, note, area FROM reporting.public_notes ORDER BY record_id ASC LIMIT %s"


class GrammarTests(TestCase):
    def test_extra_token_is_not_a_projection(self):
        with self.assertRaisesRegex(pg.Denied, "^DENIED$"):
            pg.projection("notes", ONE + b" OFFSET 1", (5,))

    def test_exact_reviewed_shapes(self):
        for name, raw, columns in (
            ("notes", ONE, ("record_id", "note")),
            ("notes-area", TWO, ("record_id", "note", "area")),
        ):
            tree = pg.projection(name, raw, (5,))
            self.assertEqual(tree.columns, columns)
            self.assertEqual(tree.view, "reporting.public_notes")
            self.assertEqual(tree.limit, 5)
            self.assertEqual(tree.key, "record_id")
            self.assertEqual(tree.direction, "ASC")

    def test_mutation_and_scope_matrix(self):
        for extra in (
            b" ",
            b";",
            b" --comment",
            b" FOR UPDATE",
            b"; SELECT 1",
            b"\x00",
            b"\n",
            b"/*x*/",
            b"x" * 1000,
        ):
            with self.assertRaises(pg.Denied):
                pg.projection("notes", ONE + extra, (5,))
        for old, new in (
            (b" ", b"  "),
            (b" ", b"\t"),
            (b" ", b"\xc2\xa0"),
            (b"SELECT", b"select"),
            (b"note", b"note::text"),
            (b"note", b"lower(note)"),
            (b"SELECT", b"WITH x AS (SELECT 1) SELECT"),
            (b"note", b"note, note"),
            (b"record_id, note", b"note, record_id"),
            (b"public_notes", b"other"),
            (b"note", b'"note"'),
            (b"note", b"\xff"),
            (b"ASC", b"DESC"),
            (b"BY record_id", b"BY note"),
            (b"%s", b"$1"),
            (b"%s", b"5"),
            (b"ORDER", b"JOIN"),
        ):
            with self.assertRaises(pg.Denied):
                pg.projection("notes", ONE.replace(old, new, 1), (5,))
        for name, raw in (
            ("notes-area", ONE),
            ("notes", TWO),
            ("metadata", ONE),
            ("notes", bytearray(ONE)),
            ("notes", ONE.decode()),
            ("notes", b""),
            ("notes", b"SELECT"),
        ):
            with self.assertRaises(pg.Denied):
                pg.projection(name, raw, (5,))
        for params in (
            (0,),
            (4,),
            (6,),
            (True,),
            (5.0,),
            ("5",),
            (5, 5),
            (),
            [5],
            None,
        ):
            with self.assertRaises(pg.Denied):
                pg.projection("notes", ONE, params)

    def test_each_single_byte_substitution_and_truncation(self):
        for name, raw in (("notes", ONE), ("notes-area", TWO)):
            for i in range(len(raw)):
                for bad in (raw[:i], raw[:i] + bytes([raw[i] ^ 1]) + raw[i + 1 :]):
                    with self.assertRaises(pg.Denied):
                        pg.projection(name, bad, (5,))
