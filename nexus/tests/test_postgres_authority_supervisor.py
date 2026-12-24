"""Synthetic Q1 controls. No operational binding or database."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from typing import Any
from unittest import TestCase

from nexus import postgres_authority as pg
from nexus.tests import postgres_authority_lab as lab
from nexus.tests import postgres_authority_supervisor as q
from nexus.tests.test_postgres_authority_lab import Supervisor


def malformed(key: str, value: object) -> dict[str, Any]:
    return {key: value}


ROLES = ("initiator", "guardian", "controller", "worker")
CAPS = tuple(q.Cap(role, "bound-" + role, 50, 250000) for role in ROLES)


def readings(cpu: int, peak: int, fds: int) -> q.Samples:
    return tuple(
        q.Sample(cap.role, cap.binding, "process-" + cap.role, cpu, peak, fds)
        for cap in CAPS
    )


class MeterTests(TestCase):
    def setUp(self):
        self.limits = Supervisor().limits
        self.caps = CAPS
        self.peaks = readings(50, 250000, 64)
        self.meter = q.Meter(self.limits, self.caps)

    def test_envelope_requires_four_role_bound_partitions(self):
        for caps in (
            self.caps[:-1],
            list(self.caps),
            self.caps[::-1],
            (self.caps[1],) + self.caps[1:],
            (replace(self.caps[0], binding=self.caps[1].binding),) + self.caps[1:],
            *(
                (bad,) + self.caps[1:]
                for bad in (
                    (40,),
                    [40, 1],
                    replace(CAPS[0], binding=""),
                    replace(CAPS[0], cpu_ms=True),
                    replace(CAPS[0], rss_bytes=0),
                    replace(CAPS[0], cpu_ms=51),
                    replace(CAPS[0], rss_bytes=250001),
                )
            ),
        ):
            with self.subTest(caps=caps), self.assertRaises(pg.Denied):
                invalid_caps: Any = caps
                q.Meter(self.limits, invalid_caps)
        maxima = lab.Limits(
            60000,
            5000,
            30000,
            512 << 20,
            2 << 30,
            1 << 20,
            4 << 20,
            1,
            1,
            2000,
            1000,
            64 << 10,
            86400000,
        )
        q.Meter(maxima, self.caps)
        for key in maxima.__dataclass_fields__:
            value = getattr(maxima, key)
            for bad in (0, True, value + 1):
                with self.subTest(key=key, bad=bad), self.assertRaises(pg.Denied):
                    q.Meter(replace(maxima, **{key: bad}), self.caps)

    def test_charge_before_use_and_cumulative_limits(self):
        half = {
            "disk": 25000,
            "pipe": 10000,
            "metadata": 1500,
            "audit": 500,
            "staging": 256 << 20,
        }
        self.meter.charge(**half)
        self.meter.charge(**half)
        self.assertEqual(
            self.meter.observe(self.peaks),
            lab.Usage(200, 1000000, 50000, 20000, 3000, 1, 1, 1000),
        )
        for key in half:
            for bad in (1, -1, False):
                with self.subTest(key=key, bad=bad), self.assertRaises(pg.Denied):
                    self.meter.charge(**{key: bad})

    def test_individual_high_water_and_sample_integrity(self):
        samples = readings(2, 3, 10)
        self.assertEqual(
            self.meter.observe(samples), lab.Usage(8, 12, 0, 0, 0, 1, 1, 0)
        )
        for invalid in (
            samples[:-1],
            list(samples),
            samples[::-1],
            *(
                (bad,) + samples[1:]
                for bad in (
                    replace(samples[0], cpu_ms=1),
                    replace(samples[0], rss_bytes=2),
                    replace(samples[0], cpu_ms=51),
                    replace(samples[0], rss_bytes=250001),
                    replace(samples[0], descriptors=-1),
                    replace(samples[0], descriptors=65),
                    replace(samples[0], descriptors=True),
                    replace(samples[0], process="replacement"),
                    replace(samples[0], binding=samples[1].binding),
                    replace(samples[0], **malformed("final", 1)),
                    samples[1],
                    (2,),
                    [2, 3, 0],
                )
            ),
        ):
            with self.subTest(sample=invalid), self.assertRaises(pg.Denied):
                sample: Any = invalid
                self.meter.observe(sample)

    def test_processes_are_distinct_and_final_usage_is_immutable(self):
        samples = readings(1, 1, 1)
        collision = replace(samples[1], process=samples[0].process)
        with self.assertRaises(pg.Denied):
            self.meter.observe((samples[0], collision, *samples[2:]))
        ended = (samples[0],) + tuple(
            replace(s, descriptors=0, final=True) for s in samples[1:]
        )
        exited = frozenset(ROLES[1:])
        self.assertEqual(self.meter.observe(ended, exited=exited).cpu_ms, 4)
        with self.assertRaises(pg.Denied):
            self.meter.observe(
                (*ended[:-1], replace(ended[-1], cpu_ms=2)), exited=exited
            )

    def test_cleanup_reserves_interruption_time(self):
        for limits in (
            replace(self.limits, interrupt_ms=101),
            replace(self.limits, cleanup_ms=500),
        ):
            with self.assertRaises(pg.Denied):
                q.Meter(limits, self.caps)


class Host(Supervisor):
    def __init__(self):
        super().__init__()
        self.limits = replace(
            self.limits, disk_bytes=2 << 20, pipe_bytes=1 << 20, metadata_bytes=1 << 20
        )
        self.pin()
        self.launch = replace(self.launch, expires=10000)
        self.live = replace(self.live, launch=self.launch)
        self.snapshot = replace(self.snapshot, launch=self.launch)
        self.value = bytearray(range(16))
        self.permit = q.Permit(
            self.request(),
            1,
            95,
            9000,
            (
                "host",
                "native-ubuntu-24.04-amd64",
                "boot",
                "session",
                "console",
                "operator",
            ),
            "a" * 64,
            "b" * 64,
            sha256(self.value).hexdigest(),
            CAPS,
            "0" * 64,
        )
        self.seal = self.permit.digest()
        self.witness = q.Witness(
            self.seal,
            1,
            self.permit.identity,
            "a" * 64,
            "b" * 64,
            "channel",
            q.CONTROLS,
            self.live,
            readings(15, 1000, 5),
            q.Slot(0, "READY", self.permit.predecessor),
        )
        self.record = q.Slot(0, "READY", "0" * 64)
        self.transitions: list[str] = []
        self.fail = ""
        self.hooks: dict[str, Any] = {}
        self.calls: list[str] = []
        self.delay: dict[str, int] = {}
        self.on_stage: Any = None
        self.outcome_changes: dict[str, Any] = {}
        self.proof_changes: dict[str, Any] = {}
        self.controller_changes: dict[str, Any] = {}
        self.compare_override: Any = None
        self.active = False
        self.projection = tuple(
            (m.name, 0 if m.target else len(m.name), m.target)
            for m in self.inputs.members
        )
        self.bad_bytes = False
        self.reads = 0

    def inventory(self, deadline):
        self.step("inventory")
        return self.projection

    def read(self, name, offset, size, deadline):
        self.reads += 1
        if self.reads == 1:
            self.step("read")
        raw = b"substituted" if self.bad_bytes else name.encode()
        return raw[offset : offset + size]

    def step(self, name):
        self.calls.append(name)
        if name in self.hooks:
            self.hooks[name](self)
        self.now += self.delay.get(name, 0)
        if self.fail == name:
            raise OSError("private diagnostic")

    def attest(self):
        self.step("attest")
        self.witness = replace(self.witness, custody=self.record)
        if self.record.state == "READY":
            return replace(self.witness, samples=self.witness.samples[:2])
        return self.witness

    def deliver(self, seal):
        self.step("deliver")
        return self.value

    def slot(self):
        if "slot" in self.hooks:
            self.hooks["slot"](self)
        return self.record

    def exchange(self, previous, next_slot, deadline):
        self.step("before-" + next_slot.state)
        if self.record != previous:
            return False
        self.transitions.append(next_slot.state)
        self.record = next_slot
        self.step("after-" + next_slot.state)
        return True

    def stage(self, meter, deadline):
        self.active = True
        self.step("stage")
        if self.on_stage:
            self.on_stage()
        meter.charge(disk=4096, staging=4096)
        return True

    def measure(self, meter, deadline):
        self.step("measure")
        meter.charge(disk=4096)
        return self.snapshot

    def compare(self, facts, deadline):
        self.step("worker")
        if self.compare_override is not None:
            return self.compare_override
        return q.worker(facts, self.inputs.digest(), self.seal)

    def remove(self, seal, interrupt_by, deadline):
        self.step("remove")
        self.active = False

    def observe(self, challenge, deadline):
        self.retire("worker")
        self.step("observe")
        values = {
            "challenge": challenge,
            "observed": self.now,
            "remaining": int(self.active),
            "launch": self.launch,
        }
        values.update(self.proof_changes)
        return replace(self.proof_record, **values)

    def retire(self, role):
        self.witness = replace(
            self.witness,
            samples=tuple(
                replace(s, descriptors=0, final=True) if s.role == role else s
                for s in self.witness.samples
            ),
        )

    def controller_exit(self, challenge, deadline):
        self.retire("controller")
        self.step("controller-exit")
        return replace(
            q.ControllerExit(
                self.seal,
                challenge,
                self.now,
                "process-controller",
                "process-guardian",
                True,
                0,
            ),
            **self.controller_changes,
        )

    def finish(self, pending, challenge, deadline):
        self.retire("guardian")
        self.step("finish")
        samples = self.witness.samples
        return replace(
            q.Exit(
                self.seal,
                1,
                challenge,
                self.now,
                0,
                True,
                True,
                True,
                self.witness.samples,
                samples[0].process,
                samples[1].process,
                True,
            ),
            **self.outcome_changes,
        )

    def run_once(self):
        return q.supervise(self.permit, self)


class CustodyTests(TestCase):
    def test_native_login_and_boot_must_match_the_operator(self):
        for index, value in ((1, "wsl"), (2, ""), (4, ""), (5, "other")):
            h = Host()
            identity = list(h.permit.identity)
            identity[index] = value
            h.permit = replace(h.permit, **malformed("identity", tuple(identity)))
            h.seal = h.permit.digest()
            h.witness = replace(h.witness, identity=h.permit.identity, seal=h.seal)
            self.assertEqual(h.run_once(), "DENIED")
            self.assertNotIn("deliver", h.calls)

    def test_receipt_requires_independent_normal_exit_and_final_charges(self):
        for field, value in (
            ("initiator", "process-guardian"),
            ("guardian", "process-controller"),
            ("normal_guardian_exit", False),
        ):
            h = Host()
            h.outcome_changes[field] = value
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.record.state, "PENDING_ACK")
        for field, reading in (
            ("cpu_ms", 0),
            ("rss_bytes", 0),
            ("descriptors", 1),
            ("final", False),
            ("process", "reused"),
        ):
            h = Host()
            end = [replace(s, descriptors=0, final=True) for s in h.witness.samples]
            end[0] = h.witness.samples[0]
            end[-1] = replace(end[-1], **malformed(field, reading))
            h.outcome_changes["samples"] = tuple(end)
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.run_once(), "DENIED")

    def test_no_legacy_topology_even_with_matching_seal(self):
        h = Host()
        old: Any = ((40, 200000),) * 5
        h.permit = replace(h.permit, caps=old)
        h.seal = h.permit.digest()
        h.witness = replace(h.witness, seal=h.seal)
        self.assertEqual(h.run_once(), "DENIED")
        self.assertNotIn("deliver", h.calls)

    def test_legacy_windows_identity_is_not_a_linux_session(self):
        h = Host()
        old: Any = ("host", "ubuntu-24.04", "sid", "session")
        h.permit = replace(h.permit, identity=old)
        h.seal = h.permit.digest()
        h.witness = replace(h.witness, seal=h.seal, identity=old)
        self.assertEqual(h.run_once(), "DENIED")
        self.assertFalse(h.transitions)

    def test_unwitnessed_final_usage_cannot_release(self):
        h = Host()
        h.outcome_changes["samples"] = h.witness.samples
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(h.record.state, "PENDING_ACK")

    def test_one_permit_covers_stage_to_witnessed_exit(self):
        h = Host()
        self.assertEqual(h.run_once(), "CHECKED")
        self.assertEqual(h.transitions, ["RESERVED", "INSPECTING", "PENDING_ACK"])
        self.assertEqual(
            [c for c in h.calls if c != "attest"],
            [
                "deliver",
                "before-RESERVED",
                "after-RESERVED",
                "inventory",
                "read",
                "stage",
                "before-INSPECTING",
                "after-INSPECTING",
                "measure",
                "worker",
                "remove",
                "observe",
                "controller-exit",
                "before-PENDING_ACK",
                "after-PENDING_ACK",
                "finish",
            ],
        )
        self.assertEqual(h.value, bytearray(16))
        self.assertFalse(h.active)
        self.assertEqual(h.run_once(), "DENIED")
        self.assertEqual(h.calls.count("stage"), 1)

    def test_authority_precedes_any_credential_or_stage(self):
        for field, value in (
            ("identity", ("host", "ubuntu-24.04", "another", "session")),
            ("seal", "0" * 64),
            ("closure", "b" * 64),
            ("generation", True),
            ("receipt", "c" * 64),
            ("channel", "other"),
        ):
            with self.subTest(field=field):
                h = Host()
                h.witness = replace(h.witness, **malformed(field, value))
                self.assertEqual(h.run_once(), "DENIED")
                self.assertNotIn("deliver", h.calls)
                self.assertFalse(h.transitions)

    def test_every_required_control_blocks_independently(self):
        controls = frozenset(
            [
                "interactive",
                "confirmed",
                "native-login",
                "exclusive-console",
                "boot-and-session",
                "trusted-namespace",
                "same-user-excluded",
                "no-impersonation",
                "protected-bootstrap",
                "clean-maps",
                "direct-parent",
                "exclusive-pipes",
                "private-handles",
                "no-proof-inheritance",
                "stable-root",
                "signed-provenance",
                "security-cleared",
                "read-only",
                "no-links-or-mount-swaps",
                "inherited-hard-limits",
                "independent-high-water",
                "watchdog",
                "disk-accounting",
                "isolated-roles",
                "no-network",
                "no-exec",
                "pidfd",
                "observer",
                "durable-custody",
                "current-clock",
                "unique-run-and-nonce",
            ]
        )
        self.assertEqual(q.CONTROLS, controls)
        for control in sorted(controls):
            with self.subTest(control=control):
                h = Host()
                h.witness = replace(h.witness, controls=q.CONTROLS - {control})
                self.assertEqual(h.run_once(), "DENIED")
                self.assertNotIn("deliver", h.calls)

    def test_altered_untrusted_permit(self):
        h = Host()
        self.assertEqual(q.supervise(replace(h.permit, closure="e" * 64), h), "DENIED")
        self.assertNotIn("deliver", h.calls)

    def test_invalid_even_with_matching_digest(self):
        for key, v in (
            ("issued", 101),
            ("issued", False),
            ("signer_expiry", 100),
            ("commitment", ""),
            ("generation", 0),
            ("identity", ("host", "foreign", "sid", "session")),
            ("closure", "bad"),
        ):
            with self.subTest(key=key):
                h = Host()
                h.permit = replace(h.permit, **malformed(key, v))
                h.witness = replace(
                    h.witness,
                    seal=h.permit.digest(),
                    closure=h.permit.closure,
                    identity=h.permit.identity,
                )
                self.assertEqual(h.run_once(), "DENIED")
                self.assertFalse(h.transitions)

    def test_current_decision_required_before_claim(self):
        for key, v in (
            ("observed", 50),
            ("observed", 101),
            ("worker", "unexpected"),
            ("mapping_revision", 2),
            ("policy_revision", True),
            ("rights", ()),
        ):
            with self.subTest(key=key):
                h = Host()
                h.witness = replace(
                    h.witness, decision=replace(h.live, **malformed(key, v))
                )
                self.assertEqual(h.run_once(), "DENIED")
                self.assertFalse(h.transitions)

    def test_truncated_extended_substituted_secret_wiped(self):
        for value in (bytearray(15), bytearray(16), bytearray(range(17))):
            h = Host()
            h.value = value
            self.assertEqual(h.run_once(), "DENIED")
            self.assertFalse(any(value))
            self.assertFalse(h.transitions)

    def test_race_rejected_before_stage(self):
        h = Host()
        other: Any = Host()
        other.slot = h.slot
        other.exchange = h.exchange
        results = []
        h.on_stage = lambda: results.append(other.run_once())
        self.assertEqual(h.run_once(), "CHECKED")
        self.assertEqual(results, ["DENIED"])
        self.assertNotIn("stage", other.calls)
        self.assertNotIn("remove", other.calls)

    def test_restart_never_clears_a_claim_or_torn_generation(self):
        for state in (
            "RESERVED",
            "INSPECTING",
            "QUARANTINE",
            "PENDING_ACK",
            "CORRUPT",
            "READY",
        ):
            h = Host()
            h.record = q.Slot(int(state == "READY"), state, "0" * 64)
            self.assertEqual(h.run_once(), "DENIED")
            self.assertFalse(h.transitions)

    def test_durable_failures_no_replay_or_foreign_cleanup(self):
        for state in ("RESERVED", "INSPECTING", "PENDING_ACK"):
            for point in ("before-", "after-"):
                with self.subTest(point=point, state=state):
                    h = Host()
                    h.fail = point + state
                    self.assertNotEqual(h.run_once(), "CHECKED")
                    if state == "RESERVED":
                        self.assertNotIn("stage", h.calls)
                        self.assertNotIn("remove", h.calls)
                    else:
                        self.assertFalse(h.active)
                    if h.record.state != "READY":
                        second = Host()
                        second.record = h.record
                        self.assertEqual(second.run_once(), "DENIED")


class InspectionTests(TestCase):
    def test_static_projection_substitution(self):
        for members in ((), Host().inputs.members[:-1], Host().inputs.members[::-1]):
            h = Host()
            h.snapshot = replace(h.snapshot, inputs=replace(h.inputs, members=members))
            self.assertNotEqual(h.run_once(), "CHECKED")
            self.assertNotIn("worker", h.calls)
            self.assertFalse(h.active)

    def test_worker_rejects_mismatched_independent_pin(self):
        h = Host()
        with self.assertRaises(pg.Denied):
            q.worker(h.inputs, "b" * 64, h.seal)

    def test_missing_swapped_or_extra_worker_response(self):
        for value in (
            b"",
            b"ok",
            b"x" * 65,
            b"x" * 64,
            q.worker(Host().inputs, Host().inputs.digest(), "a" * 64),
        ):
            h = Host()
            h.compare_override = value
            self.assertNotEqual(h.run_once(), "CHECKED")
            self.assertNotIn("finish", h.calls)
            self.assertFalse(h.active)

    def test_loader_and_inactive_candidate(self):
        for key, v in (
            ("clean_loader", False),
            ("root_mode", 0o700),
            ("dependencies_verified", False),
            ("connections", 1),
            ("clusters", 1),
            ("interpreter", "python"),
            ("read_only", False),
        ):
            h = Host()
            h.snapshot = replace(h.snapshot, **malformed(key, v))
            self.assertNotEqual(h.run_once(), "CHECKED")
            self.assertNotIn("finish", h.calls)
            self.assertNotIn("worker", h.calls)

    def test_stage_loss_and_policy_change_are_disposed_before_inspection(self):
        for fault in ("stage", "attest", "revision"):
            h = Host()

            def revoke(h=h):
                h.witness = replace(
                    h.witness, decision=replace(h.live, policy_revision=8)
                )

            h.on_stage = revoke
            h.fail = fault
            self.assertNotEqual(h.run_once(), "CHECKED")
            self.assertNotIn("worker", h.calls)
            self.assertFalse(h.active)
            if fault != "attest":
                self.assertIn("remove", h.calls)
                self.assertEqual(h.record.state, "QUARANTINE")

    def test_lost_observation_or_failed_disposal_quarantines(self):
        for fault in ("remove", "observe", "worker", "measure"):
            h = Host()
            h.fail = fault
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.record.state, "QUARANTINE")
            self.assertNotIn("finish", h.calls)
            self.assertEqual(h.calls.count("remove"), 1)

    def test_stale_disposal_and_surviving_handle(self):
        for key, v in (
            ("remaining", 1),
            ("observed", 99),
            ("challenge", object()),
            ("observer", "other"),
        ):
            h = Host()
            h.proof_changes = {key: v}
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.record.state, "QUARANTINE")

    def test_missing_final_acknowledgment_keeps_durable_fence(self):
        for key, v in (
            ("controller_reaped", False),
            ("guardian_reaped", False),
            ("remaining", 1),
            ("challenge", object()),
            ("observed", 99),
            ("generation", True),
            ("seal", "f" * 64),
            ("samples", ()),
        ):
            h = Host()
            h.outcome_changes = {key: v}
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.record.state, "PENDING_ACK")

    def test_timeout_or_stale_snapshot_cannot_report_success(self):
        for phase, millis in (
            ("stage", 10000),
            ("measure", 400),
            ("observe", 50),
            ("finish", 50),
            ("finish", -1),
        ):
            with self.subTest(phase=phase):
                h = Host()
                h.delay[phase] = millis
                self.assertNotEqual(h.run_once(), "CHECKED")
                self.assertFalse(h.active)

    def test_standalone_cache_guard(self):
        from evaluation.dependencies.cache_exclusion.test_cache_exclusion import (
            check_source,
        )

        path = Path(q.__file__)
        self.assertEqual(
            path.resolve(),
            Path("nexus/tests/postgres_authority_supervisor.py").resolve(),
        )
        check_source(path, path.read_text("utf8"))


class NativeReview(TestCase):
    def test_controller_requires_fresh_independent_empty_witness(self):
        for field, bad in (
            ("challenge", object()),
            ("normal", False),
            ("remaining", 1),
            ("observed", 99),
            ("observer", "process-controller"),
            ("process", "replacement"),
            ("seal", "bad"),
        ):
            with self.subTest(field=field):
                h = Host()
                h.controller_changes[field] = bad
                self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
                self.assertEqual(h.record.state, "QUARANTINE")
                self.assertNotIn("finish", h.calls)

    def test_retired_worker_cannot_resume_or_revise_charges(self):
        for field, value in (("cpu_ms", 16), ("final", False)):
            h = Host()

            def change(host, key=field, charge=value):
                samples = host.witness.samples
                host.witness = replace(
                    host.witness,
                    samples=(
                        *samples[:-1],
                        replace(samples[-1], **malformed(key, charge)),
                    ),
                )

            h.hooks["controller-exit"] = change
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertEqual(h.record.state, "QUARANTINE")

    def test_final_slot_wait_rechecks_revocation(self):
        h = Host()

        def after_exit(host):
            def revoke(owner):
                owner.witness = replace(
                    owner.witness, controls=q.CONTROLS - {"confirmed"}
                )

            def first(owner):
                owner.hooks["slot"] = revoke

            host.hooks["slot"] = first

        h.hooks["finish"] = after_exit
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")

    def test_slot_substitution_during_attestation(self):
        h = Host()

        def replace_record(host):
            host.record = replace(host.record, seal="f" * 64)

        h.hooks["attest"] = replace_record
        self.assertEqual(h.run_once(), "DENIED")
        self.assertNotIn("deliver", h.calls)

    def test_blank_console_is_no_proof(self):
        h = Host()
        h.permit = replace(h.permit, identity=(*h.permit.identity[:4], " ", "operator"))
        h.seal = h.permit.digest()
        h.witness = replace(h.witness, seal=h.seal, identity=h.permit.identity)
        self.assertEqual(h.run_once(), "DENIED")

    def test_no_underreported_resource_may_reach_worker(self):
        for key in (
            "cpu_ms",
            "rss_bytes",
            "disk_bytes",
            "metadata_bytes",
            "pipe_bytes",
            "audit_bytes",
        ):
            with self.subTest(resource=key):
                h = Host()
                usage = replace(
                    h.snapshot.usage, **malformed(key, getattr(h.limits, key))
                )
                h.snapshot = replace(h.snapshot, usage=usage)
                self.assertNotIn(h.run_once(), ("CHECKED",))
                self.assertNotIn("worker", h.calls)

    def test_exits_witnessed_in_order(self):
        h = Host()

        def disposed(host):
            samples = host.witness.samples
            host.witness = replace(
                host.witness,
                samples=(
                    *samples[:-1],
                    replace(samples[-1], final=True, descriptors=0),
                ),
            )

        h.hooks["observe"] = disposed
        self.assertEqual(h.run_once(), "CHECKED")
        self.assertLess(
            h.calls.index("controller-exit"), h.calls.index("before-PENDING_ACK")
        )

    def test_controller_loss_cannot_commit_pending_ack(self):
        h = Host()
        h.fail = "controller-exit"
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(h.record.state, "QUARANTINE")


class ReviewCases(TestCase):
    def test_standalone_and_unused_database_ports_refuse(self):
        import runpy

        with self.assertRaises(SystemExit) as status:
            runpy.run_path(q.__file__, run_name="__main__")
        self.assertEqual(status.exception.code, 4)
        for action in (q._Guardian.commit, q._Guardian.proof, q._Guardian.outcome):
            with self.assertRaises(pg.Denied):
                action(None)

    def test_wrong_prior_binding_or_lost_custody(self):
        for phase in ("initial", "stage", "measure", "finish"):
            with self.subTest(phase=phase):
                h = Host()

                def replace_slot(host):
                    host.record = q.Slot(0, "READY", "f" * 64)

                if phase == "initial":
                    replace_slot(h)
                else:
                    h.hooks[phase] = replace_slot
                self.assertNotEqual(h.run_once(), "CHECKED")
                if phase != "finish":
                    self.assertNotIn("worker", h.calls)
                if phase == "initial":
                    self.assertNotIn("stage", h.calls)

    def test_wait_invalidates_dispatch(self):
        def revoke(h):
            h.witness = replace(h.witness, decision=replace(h.live, policy_revision=8))

        for phase in ("deliver", "measure"):
            with self.subTest(phase=phase):
                h = Host()
                h.hooks[phase] = revoke
                self.assertNotEqual(h.run_once(), "CHECKED")
                self.assertNotIn("worker", h.calls)
                if phase == "deliver":
                    self.assertFalse(h.transitions)

    def test_interrupt_fences_staging_or_held_worker(self):
        def interrupt(h):
            raise KeyboardInterrupt

        for phase in ("stage", "worker", "remove"):
            with self.subTest(phase=phase):
                h = Host()
                h.hooks[phase] = interrupt
                try:
                    status = h.run_once()
                except KeyboardInterrupt:
                    status = "uncaught"
                self.assertEqual(h.record.state, "QUARANTINE")
                self.assertEqual(status, "CLEANUP_UNCONFIRMED")
                self.assertEqual(h.calls.count("remove"), 1)
                self.assertEqual(h.active, phase == "remove")

    def test_independent_sample_cannot_hide_excess_usage(self):
        h = Host()
        h.snapshot = replace(h.snapshot, usage=replace(h.snapshot.usage, cpu_ms=201))
        self.assertNotEqual(h.run_once(), "CHECKED")
        self.assertNotIn("worker", h.calls)

    def test_reservation_ack_loss_never_implies_no_claim(self):
        h = Host()
        h.fail = "after-RESERVED"
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(h.record.state, "RESERVED")
        self.assertNotIn("remove", h.calls)

    def test_late_or_killed_worker(self):
        h = Host()
        h.outcome_changes = {"normal_worker_exit": False}
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(h.record.state, "PENDING_ACK")

    def test_inspection_cutoff_uses_shorter_signer_lifetime(self):
        h = Host()
        h.permit = replace(h.permit, signer_expiry=220)
        h.seal = h.permit.digest()
        h.witness = replace(h.witness, seal=h.seal)
        h.delay["measure"] = 20
        self.assertNotEqual(h.run_once(), "CHECKED")
        self.assertNotIn("worker", h.calls)

    def test_uncertain_exchange_and_cleanup(self):
        for fault in ("before-QUARANTINE", "after-QUARANTINE"):
            h = Host()
            h.fail = fault
            h.compare_override = b""
            self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
            self.assertIn(h.record.state, ("INSPECTING", "QUARANTINE"))


class ProjectionTests(TestCase):
    def test_verify_before_materializing_any_bytes(self):
        for fault in (
            "short",
            "extra",
            "swap",
            "link",
            "length",
            "negative",
            "oversize",
            "bytes",
        ):
            with self.subTest(fault=fault):
                h = Host()
                first = h.projection[0]
                h.projection = {
                    "short": h.projection[:-1],
                    "extra": h.projection + (first,),
                    "swap": h.projection[::-1],
                    "link": ((first[0], 0, "substitute"),) + h.projection[1:],
                    "length": ((first[0], first[1] - 1, ""),) + h.projection[1:],
                    "negative": ((first[0], -1, ""),) + h.projection[1:],
                    "oversize": ((first[0], 512 << 20, ""),) + h.projection[1:],
                }.get(fault, h.projection)
                h.bad_bytes = fault == "bytes"
                self.assertNotEqual(h.run_once(), "CHECKED")
                self.assertNotIn("stage", h.calls)
                if fault not in ("length", "bytes"):
                    self.assertEqual(h.reads, 0)

    def test_no_partial_write_on_read_failure(self):
        h = Host()
        h.bad_bytes = True
        self.assertNotEqual(h.run_once(), "CHECKED")
        self.assertEqual(h.reads, 1)
        self.assertFalse(h.active)

    def test_measurements_must_span_all_real_members(self):
        h = Host()
        self.assertEqual(h.run_once(), "CHECKED")
        self.assertGreaterEqual(h.reads, 1963)

    def test_refuse_unbound_new_run(self):
        self.assertEqual(q.supervise(Host().permit, None), "DENIED")

    def test_interrupted_preflight_never_accepts_a_late_result(self):
        h = Host()

        def held(host):
            host.now += 401

        h.hooks["worker"] = held
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertIn("remove", h.calls)
        self.assertNotIn("finish", h.calls)

    def test_lost_authority_at_final_ack(self):
        h = Host()

        def revoke(host):
            host.witness = replace(
                host.witness, controls=host.witness.controls - {"confirmed"}
            )

        h.hooks["finish"] = revoke
        self.assertEqual(h.run_once(), "CLEANUP_UNCONFIRMED")
        self.assertEqual(h.record.state, "PENDING_ACK")

    def test_revocation_precedes_next_read(self):
        def revoke(host):
            host.witness = replace(
                host.witness, decision=replace(host.live, policy_revision=9)
            )

        for phase, reads in (("inventory", 0), ("read", 1)):
            with self.subTest(phase=phase):
                h = Host()
                h.hooks[phase] = revoke
                self.assertNotEqual(h.run_once(), "CHECKED")
                self.assertEqual(h.reads, reads)

    def test_renewed_decision_does_not_rejuvenate_old_facts(self):
        h = Host()

        def advance(host):
            host.now = 151
            host.witness = replace(
                host.witness, decision=replace(host.live, observed=host.now)
            )

        def after_measure(host):
            host.hooks["attest"] = advance

        h.hooks["measure"] = after_measure
        self.assertNotEqual(h.run_once(), "CHECKED")
        self.assertNotIn("worker", h.calls)

    def test_final_slot_wait_cannot_extend_freshness(self):
        h = Host()

        def hold_last_read(host):
            def wait(owner):
                owner.now = 155

            def first(owner):
                owner.hooks["slot"] = wait

            host.hooks["slot"] = first

        h.hooks["finish"] = hold_last_read
        self.assertNotEqual(h.run_once(), "CHECKED")
        self.assertEqual(h.now, 155)
