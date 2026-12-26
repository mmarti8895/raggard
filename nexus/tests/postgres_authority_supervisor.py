"""Private preflight orchestration. Direct execution has no trusted issuer."""

if __name__ == "__main__":
    raise SystemExit(4)
else:
    import json
    import re
    from contextlib import suppress
    from dataclasses import astuple, dataclass, replace
    from hashlib import sha256
    from hmac import compare_digest
    from typing import Never, Protocol

    from nexus import postgres_authority as pg
    from nexus.postgres_authority import _require
    from nexus.tests import postgres_authority_lab as lab

_MAX_LIMITS = lab.Limits(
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
_ROLES = ("initiator", "guardian", "controller", "worker")
Identity = tuple[str, str, str, str, str, str]


@dataclass(frozen=True, slots=True)
class Cap:
    role: str
    binding: str
    cpu_ms: int
    rss_bytes: int


@dataclass(frozen=True, slots=True)
class Sample:
    role: str
    binding: str
    process: str
    cpu_ms: int
    rss_bytes: int
    descriptors: int
    final: bool = False


Samples = tuple[Sample, ...]


def _identity(value: str) -> bool:
    return (
        type(value) is str
        and 0 < len(value) <= 128
        and value.isprintable()
        and value.strip() == value
    )


class Meter:
    def __init__(self, limits: lab.Limits, caps: tuple[Cap, ...]):
        _require(type(limits) is lab.Limits)
        for value, ceiling in zip(astuple(limits), astuple(_MAX_LIMITS), strict=True):
            _require(type(value) is int and 0 < value <= ceiling)
        _require(limits.interrupt_ms <= limits.cleanup_ms < limits.bootstrap_ms)
        _require(type(caps) is tuple and len(caps) == len(_ROLES))
        cpu = rss = 0
        bindings: set[str] = set()
        for role, cap in zip(_ROLES, caps, strict=True):
            _require(type(cap) is Cap and type(cap.role) is str and cap.role == role)
            _require(_identity(cap.binding))
            _require(cap.binding not in bindings)
            bindings.add(cap.binding)
            for amount in (cap.cpu_ms, cap.rss_bytes):
                _require(type(amount) is int and amount > 0)
            cpu += cap.cpu_ms
            rss += cap.rss_bytes
        _require(cpu <= limits.cpu_ms and rss <= limits.rss_bytes)
        self._caps = caps
        self._samples: dict[str, Sample] = {}
        self._ceilings = (
            limits.disk_bytes,
            limits.pipe_bytes,
            limits.metadata_bytes,
            limits.audit_bytes,
            512 << 20,
        )
        self._charged = [0] * len(self._ceilings)

    def charge(
        self,
        *,
        disk: int = 0,
        pipe: int = 0,
        metadata: int = 0,
        audit: int = 0,
        staging: int = 0,
    ) -> None:
        totals = []
        amounts = (disk, pipe, metadata, audit, staging)
        for prior, charge, maximum in zip(
            self._charged, amounts, self._ceilings, strict=True
        ):
            _require(type(charge) is int and 0 <= charge <= maximum - prior)
            totals.append(prior + charge)
        self._charged = totals

    def process(self, role: str) -> str:
        return self._samples[role].process

    def observe(
        self,
        samples: Samples,
        *,
        launching: bool = False,
        exited: frozenset[str] = frozenset(),
    ) -> lab.Usage:
        # The guardian consumes the permit before the two clean child images exist.
        caps = self._caps[:2] if launching else self._caps
        _require(type(samples) is tuple and len(samples) == len(caps))
        _require(len(samples) >= len(self._samples))
        cpu = rss = 0
        processes: set[str] = set()
        for sample, cap in zip(samples, caps, strict=True):
            _require(type(sample) is Sample)
            _require(type(sample.role) is str and sample.role == cap.role)
            _require(type(sample.binding) is str and sample.binding == cap.binding)
            _require(_identity(sample.process))
            _require(sample.process not in processes)
            processes.add(sample.process)
            _require(sample.final is (cap.role in exited))
            for amount in (sample.cpu_ms, sample.rss_bytes, sample.descriptors):
                _require(type(amount) is int)
            _require(
                0 < sample.cpu_ms <= cap.cpu_ms
                and 0 < sample.rss_bytes <= cap.rss_bytes
                and 0 <= sample.descriptors <= (0 if sample.final else 64)
            )
            prior = self._samples.get(sample.role)
            if prior is not None:
                _require(sample.process == prior.process)
                _require(
                    sample.cpu_ms >= prior.cpu_ms
                    and sample.rss_bytes >= prior.rss_bytes
                )
                _require(not prior.final or sample == prior)
            cpu += sample.cpu_ms
            rss += sample.rss_bytes
        self._samples = {sample.role: sample for sample in samples}
        disk, pipe, metadata, audit, _ = self._charged
        return lab.Usage(cpu, rss, disk, pipe, metadata, 1, 1, audit)


@dataclass(frozen=True, slots=True)
class Permit:
    request: lab.Request
    generation: int
    issued: int
    signer_expiry: int
    identity: Identity
    closure: str
    receipt: str
    commitment: str
    caps: tuple[Cap, ...]
    predecessor: str

    def digest(self) -> str:
        return sha256(
            json.dumps(astuple(self), separators=(",", ":")).encode()
        ).hexdigest()


@dataclass(frozen=True, slots=True)
class Slot:
    generation: int
    state: str
    seal: str


CONTROLS = frozenset(
    {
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
    }
)


@dataclass(frozen=True, slots=True)
class Witness:
    seal: str
    generation: int
    identity: Identity
    closure: str
    receipt: str
    channel: str
    controls: frozenset[str]
    decision: pg.Decision
    samples: Samples
    custody: Slot


@dataclass(frozen=True, slots=True)
class ControllerExit:
    seal: str
    challenge: object
    observed: int
    process: str
    observer: str
    normal: bool
    remaining: int


@dataclass(frozen=True, slots=True)
class Exit:
    seal: str
    generation: int
    challenge: object
    observed: int
    remaining: int
    controller_reaped: bool
    guardian_reaped: bool
    normal_worker_exit: bool
    samples: Samples
    initiator: str
    guardian: str
    normal_guardian_exit: bool


class Host(Protocol):
    def clock(self) -> int: ...
    def attest(self) -> Witness:
        """Sample current authority and locked custody together after waits."""
        ...

    def deliver(self, seal: str) -> bytearray: ...
    def slot(self) -> Slot: ...
    def exchange(self, previous: Slot, next_slot: Slot, deadline: int) -> bool:
        """Hold exclusive custody across transitions. Compare before replacing.
        Require exclusive creation, file sync, atomic replace and directory sync.
        Fence unknown outcomes externally across restarts."""
        ...

    def inventory(self, deadline: int) -> tuple[tuple[str, int, str], ...]:
        """Bounded headers from pinned no-follow handles kept stable through stage."""
        ...

    def read(self, name: str, offset: int, size: int, deadline: int) -> bytes: ...
    def stage(self, meter: Meter, deadline: int) -> bool:
        """Materialize only verified handles. Precharge actual allocation and all I/O."""
        ...

    def measure(self, meter: Meter, deadline: int) -> lab.Snapshot: ...
    def compare(self, facts: lab.Inputs, deadline: int) -> bytes: ...
    def remove(self, seal: str, interrupt_by: int, deadline: int) -> None: ...
    def observe(self, challenge: object, deadline: int) -> lab.Disposal: ...
    def controller_exit(self, challenge: object, deadline: int) -> ControllerExit: ...
    def finish(self, pending: Slot, challenge: object, deadline: int) -> Exit: ...


def worker(facts: lab.Inputs, pin: str, seal: str) -> bytes:
    """Return a single fixed-size comparison bound to this generation and channel."""
    lab._inventory(facts)
    digest = facts.digest()
    _require(digest == pin)
    return sha256(("inspection-1/" + seal + "/" + digest).encode()).digest()


def _inactive(*args: object) -> Never:
    raise pg.Denied("DENIED")


class _Guardian:
    commit = proof = outcome = staticmethod(_inactive)

    def __init__(self, p: Permit, host: Host):
        self.p = p
        self.host = host
        self.r = p.request
        self.limits = self.r.limits
        self.meter = Meter(self.limits, p.caps)
        lab._validate(self.r)
        pg._validate(self.r.profile, self.r.launch)
        _require(
            all(
                type(n) is int and 0 < n < 2**63
                for n in (p.generation, p.issued, p.signer_expiry)
            )
        )
        _require(0 < self.r.launch.expires - p.issued <= 300000)
        _require(
            type(p.identity) is tuple
            and len(p.identity) == 6
            and p.identity[1] == "native-ubuntu-24.04-amd64"
            and p.identity[5] == self.r.launch.operator
        )
        _require(all(_identity(n) for n in p.identity))
        _require(
            all(
                type(v) is str and re.fullmatch("[0-9a-f]{64}", v)
                for v in (p.closure, p.receipt, p.commitment, p.predecessor)
            )
        )
        self.seal = p.digest()
        self.gate = lab.RootGate(self.r.inputs.root)
        self.last = p.issued
        self.expiry = min(
            self.r.launch.expires,
            p.signer_expiry,
            p.issued + self.r.profile.lifetime_ms,
        )
        self.deadline = min(self.expiry, self.clock() + 120000 + self.limits.cleanup_ms)
        self.slot = Slot(p.generation - 1, "READY", p.predecessor)
        self.verify_slot()
        self.claim_uncertain = False
        self.meter.charge(audit=256, pipe=256)
        self.previous_observation = 0
        self.cleanup_started = False
        self.snapshot_at = 0
        self.proof_at = 0
        self.exited: frozenset[str] = frozenset()
        self.usage: lab.Usage

    def verify_slot(self) -> None:
        slot = self.host.slot()
        _require(
            type(slot) is Slot and type(slot.generation) is int and slot == self.slot
        )

    def clock(self) -> int:
        now = self.host.clock()
        _require(type(now) is int and self.last <= now < 2**63)
        self.last = now
        return now

    def current(self) -> pg.Decision:
        self.verify_slot()
        w = self.host.attest()
        _require(
            type(w) is Witness
            and w.seal == self.seal
            and type(w.generation) is int
            and w.generation == self.p.generation
            and type(w.custody) is Slot
            and type(w.custody.generation) is int
            and w.custody == self.slot
        )
        _require(
            w.identity == self.p.identity
            and w.closure == self.p.closure
            and w.receipt == self.p.receipt
            and w.channel == self.r.launch.channel
        )
        _require(type(w.controls) is frozenset and w.controls == CONTROLS)
        self.usage = self.meter.observe(
            w.samples, launching=self.slot.state == "READY", exited=self.exited
        )
        now = self.clock()
        d = w.decision
        _require(
            type(d) is pg.Decision
            and type(d.observed) is int
            and 0 <= now - d.observed < self.limits.freshness_ms
        )
        _require(
            now < self.deadline
            and d.worker == self.r.inputs.runner
            and d.rights == ("test",)
        )
        p = self.r.profile
        _require(
            type(d.launch) is pg.Launch
            and type(d.launch.expires) is int
            and d.launch == self.r.launch
            and d.runtime == p.runtime
        )
        for field in ("policy_revision", "mapping_revision", "credential_revision"):
            revision = getattr(d, field)
            _require(type(revision) is int and revision == getattr(p, field))
        _require(d.observed >= self.previous_observation)
        self.previous_observation = d.observed
        return d

    def advance(self, state: str, deadline: int) -> None:
        new = Slot(self.p.generation, state, self.seal)
        _require(self.host.exchange(self.slot, new, deadline) is True)
        self.slot = new
        self.verify_slot()
        _require(self.clock() < deadline)

    def consume(self, launch: pg.Launch) -> bool:
        _require(launch == self.r.launch and self.slot.state == "READY")
        self.meter.charge(pipe=16)
        value = self.host.deliver(self.seal)
        _require(type(value) is bytearray)
        try:
            _require(
                len(value) == 16
                and compare_digest(sha256(value).hexdigest(), self.p.commitment)
            )
        finally:
            value[:] = bytes(len(value))
        cutoff = self.deadline - self.limits.cleanup_ms
        _require(self.clock() < cutoff)
        self.current()
        _require(self.clock() < cutoff)
        self.claim_uncertain = True
        self.advance("RESERVED", cutoff)
        return True

    def reserve(self, launch: pg.Launch, root: str, deadline: int) -> bool:
        _require(
            self.slot.state == "RESERVED"
            and launch == self.r.launch
            and root == self.gate.root
        )
        cutoff = min(deadline, self.deadline - self.limits.cleanup_ms)
        _require(self.clock() < cutoff)
        self.advance("INSPECTING", cutoff)
        return True

    def inspect(self, launch: pg.Launch, deadline: int) -> lab.Snapshot:
        deadline = min(deadline, self.deadline - self.limits.cleanup_ms)
        started = self.clock()
        _require(started < deadline)
        snap = self.host.measure(self.meter, deadline)
        _require(
            type(snap) is lab.Snapshot
            and snap.inputs == self.r.inputs
            and self.clock() < deadline
        )
        lab._inspect(self.r, snap, started, self.clock())
        self.current()
        for measured, charged in zip(
            astuple(snap.usage), astuple(self.usage), strict=True
        ):
            _require(measured <= charged)
        frame = worker(snap.inputs, self.r.profile.runtime, self.seal)
        size = len(json.dumps(astuple(snap.inputs), separators=(",", ":")).encode())
        self.meter.charge(metadata=size, pipe=size + len(frame))
        self.current()
        now = self.clock()
        _require(now < deadline and 0 <= now - snap.observed < self.limits.freshness_ms)
        reply = self.host.compare(snap.inputs, deadline)
        _require(type(reply) is bytes and reply == frame)
        self.current()
        self.snapshot_at = snap.observed
        return replace(snap, usage=self.usage)

    def dispose(self, launch: pg.Launch, deadline: int) -> None:
        self.cleanup_started = True
        self.deadline = min(self.deadline, deadline)
        self.host.remove(
            self.seal,
            min(self.last + self.limits.interrupt_ms, self.deadline),
            self.deadline,
        )

    def confirm_empty(
        self, launch: pg.Launch, deadline: int, challenge: object
    ) -> lab.Disposal:
        return self.host.observe(challenge, min(deadline, self.deadline))

    def release(self, proof: lab.Disposal, deadline: int) -> bool:
        self.proof_at = proof.observed
        self.exited = frozenset({"worker"})
        return self.clock() < deadline

    def quarantine(self, launch: pg.Launch, root: str) -> None:
        self.advance("QUARANTINE", self.deadline)

    def finish(self, authority: pg.Authority) -> str:
        authority.check(("test",), self.r.inputs.runner)
        barrier = object()
        started = self.clock()
        _require(started < self.deadline)
        proof = self.host.controller_exit(barrier, self.deadline)
        _require(
            type(proof) is ControllerExit
            and proof.challenge is barrier
            and proof.seal == self.seal
            and proof.normal is True
            and type(proof.remaining) is int
            and proof.remaining == 0
            and type(proof.observed) is int
            and started <= proof.observed <= self.clock() < self.deadline
            and _identity(proof.process)
            and proof.process == self.meter.process("controller")
            and _identity(proof.observer)
            and proof.observer == self.meter.process("guardian")
        )
        self.exited |= {"controller"}
        authority.check(("test",), self.r.inputs.runner)
        _require(self.clock() - self.proof_at < self.limits.freshness_ms)
        self.advance("PENDING_ACK", self.deadline)
        challenge = object()
        sent = self.clock()
        end = self.host.finish(self.slot, challenge, self.deadline)
        _require(
            type(end) is Exit
            and end.challenge is challenge
            and end.seal == self.seal
            and type(end.generation) is int
            and end.generation == self.p.generation
        )
        _require(
            end.normal_worker_exit is True
            and end.controller_reaped is True
            and end.guardian_reaped is True
            and type(end.remaining) is int
            and end.remaining == 0
        )
        self.exited |= {"guardian"}
        self.meter.observe(end.samples, exited=self.exited)
        _require(
            end.normal_guardian_exit is True
            and type(end.initiator) is str
            and end.initiator == end.samples[0].process
            and type(end.guardian) is str
            and end.guardian == end.samples[1].process
        )
        self.verify_slot()
        authority.check(("test",), self.r.inputs.runner)
        now = self.clock()
        _require(
            type(end.observed) is int and sent <= end.observed <= now < self.deadline
        )
        _require(
            now - min(self.snapshot_at, self.proof_at, end.observed)
            < self.limits.freshness_ms
        )
        return "CHECKED"

    def verify_projection(self, cutoff: int) -> None:
        pins = self.r.inputs.members
        self.meter.charge(metadata=sum(len(m.name) + len(m.target) + 8 for m in pins))
        _require(self.clock() < cutoff)
        rows = self.host.inventory(cutoff)
        self.current()
        _require(type(rows) is tuple and len(rows) == len(pins))
        for row, pin in zip(rows, pins, strict=True):
            _require(type(row) is tuple and len(row) == 3)
            name, length, target = row
            _require(
                type(name) is str
                and name == pin.name
                and type(target) is str
                and target == pin.target
            )
            _require(
                type(length) is int
                and 0 <= length <= 512 << 20
                and (not target or length == 0)
            )
        self.meter.charge(
            disk=sum(length + 1 for _, length, target in rows if not target)
        )
        for (name, length, target), pin in zip(rows, pins, strict=True):
            if target:
                continue
            digest = sha256()
            for offset in range(0, length, 65536):
                count = min(65536, length - offset)
                self.current()
                _require(self.clock() < cutoff)
                block = self.host.read(name, offset, count, cutoff)
                _require(type(block) is bytes and len(block) == count)
                digest.update(block)
            self.current()
            _require(
                self.clock() < cutoff and self.host.read(name, length, 1, cutoff) == b""
            )
            _require(digest.hexdigest() == pin.digest)

    def execute(self) -> str:
        r = self.r
        auth = pg.Authority((r.profile,), r.profile.alias, r.launch, True, self)
        cutoff = self.deadline - self.limits.cleanup_ms
        self.verify_projection(cutoff)
        auth.check(("test",), r.inputs.runner)
        _require(self.clock() < cutoff and self.host.stage(self.meter, cutoff) is True)
        auth.check(("test",), r.inputs.runner)
        start = self.clock()
        _require(start < cutoff)
        self.deadline = min(self.expiry, start + self.limits.bootstrap_ms)
        _require(lab.preflight(r, self) == "CHECKED")
        return self.finish(auth)

    def run(self) -> str:
        r = self.r
        try:
            return pg._call(self.execute)
        except (pg.Denied, KeyboardInterrupt):
            if self.slot.state == "READY":
                return "CLEANUP_UNCONFIRMED" if self.claim_uncertain else "DENIED"
            if not self.cleanup_started:
                with suppress(Exception, KeyboardInterrupt):
                    self.dispose(r.launch, self.last + self.limits.cleanup_ms)
            if self.slot.state in ("RESERVED", "INSPECTING"):
                with suppress(Exception, KeyboardInterrupt):
                    self.quarantine(r.launch, self.gate.root)
            return "CLEANUP_UNCONFIRMED"


def supervise(permit: Permit, host: Host | None) -> str:
    """Offline policy entry. No OS provider or ambient approval is installed."""
    try:
        if host is None:
            return "DENIED"
        return pg._call(_Guardian, permit, host).run()
    except (pg.Denied, KeyboardInterrupt):
        return "DENIED"
