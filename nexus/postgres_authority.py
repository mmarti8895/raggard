"""Private policy model operating on typed, independently verified inputs."""

import json
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from dataclasses import astuple, dataclass
from hashlib import sha256
from typing import Protocol


class Denied(Exception):
    """No authority to proceed."""


def _require(ok: bool) -> None:
    if not ok:
        raise Denied("DENIED")


@dataclass(frozen=True, slots=True)
class Profile:
    alias: str
    run: str
    issuer: str
    operator: str
    principal: str
    tenant: str
    project: str
    node: str
    purpose: str
    destination: str
    role: str
    credential: str
    policy_revision: int
    credential_revision: int
    mapping_revision: int
    projection: str
    definition: str
    runtime: str
    limits: str
    disposal_owner: str
    rights: tuple[str, ...]
    lifetime_ms: int
    freshness_ms: int

    def digest(self) -> str:
        encoded = json.dumps(astuple(self), separators=(",", ":")).encode()
        return sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class Launch:
    digest: str
    issuer: str
    operator: str
    principal: str
    tenant: str
    run: str
    purpose: str
    channel: str
    nonce: str
    expires: int


@dataclass(frozen=True, slots=True)
class Decision:
    launch: Launch
    runtime: str
    policy_revision: int
    credential_revision: int
    mapping_revision: int
    rights: tuple[str, ...]
    observed: int
    worker: str


@dataclass(frozen=True, slots=True)
class Turn:
    launch: Launch
    key: str
    action: str
    generation: int
    snapshot: str
    rights: tuple[str, ...]
    deadline: int
    previous: str = ""


@dataclass(frozen=True, slots=True)
class Event:
    turn: Turn
    phase: str
    recipient: str
    worker: str
    generation: int
    observation: int
    samples: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Receipt:
    event: Event


class Provider(Protocol):
    def commit(self, event: Event) -> Receipt: ...
    def proof(self, turn: Turn, worker: str, stage: str) -> bool: ...
    def outcome(self, event: Event) -> bool: ...
    def clock(self) -> int: ...
    def current(self) -> Decision: ...
    def consume(self, launch: Launch) -> bool: ...


_RIGHTS = frozenset(
    (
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
)


def _name(value: str) -> bool:
    return (
        type(value) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}", value) is not None
    )


def _number(n: int) -> bool:
    return type(n) is int and 0 < n < 2**63


def _rights(values: tuple[str, ...], allowed: frozenset[str]) -> bool:
    return (
        type(values) is tuple
        and 0 < len(values) <= len(allowed)
        and all(type(v) is str and v in allowed for v in values)
        and len(set(values)) == len(values)
    )


def _validate(p: Profile, launch: Launch) -> None:
    _require(
        all(
            _name(v)
            for v in (
                p.alias,
                p.run,
                p.issuer,
                p.operator,
                p.principal,
                p.tenant,
                p.project,
                p.node,
                p.purpose,
                p.destination,
                p.role,
                p.credential,
                p.disposal_owner,
                launch.channel,
                launch.nonce,
            )
        )
    )
    _require(
        all(
            _number(n)
            for n in (
                p.policy_revision,
                p.credential_revision,
                p.mapping_revision,
                p.lifetime_ms,
                p.freshness_ms,
                launch.expires,
            )
        )
    )
    _require(
        p.lifetime_ms <= 900000
        and p.freshness_ms <= p.lifetime_ms
        and type(p.projection) is str
        and p.projection in ("notes", "notes-area")
    )
    _require(
        all(
            type(v) is str and re.fullmatch("[0-9a-f]{64}", v)
            for v in (p.definition, p.runtime, p.limits)
        )
    )
    _require(_rights(p.rights, _RIGHTS))
    _require(
        launch
        == Launch(
            p.digest(),
            p.issuer,
            p.operator,
            p.principal,
            p.tenant,
            p.run,
            p.purpose,
            launch.channel,
            launch.nonce,
            launch.expires,
        )
    )


_OPERATIONS = {
    "test": ("test",),
    "discover": ("discover",),
    "preview": ("scan", "key", "sample"),
    "page": ("scan", "key", "sample"),
    "approve": ("scan", "key", "read", "index"),
    "refresh": ("scan", "key", "read", "index"),
    "search": ("scan", "key", "read", "display"),
    "cite": ("scan", "key", "read", "display"),
    "count": ("scan", "key", "read", "display", "count"),
}
_READS = ("search", "cite", "count")
_OBSERVATION = (
    ("credential", "reader"),
    ("scan", "reader"),
    ("result", "parent"),
    ("accept", "controller"),
)


def _call[**P, T](port: Callable[P, T], *args: P.args, **kwargs: P.kwargs) -> T:
    """Translate private adapter failures outside the original exception context."""
    with suppress(Exception):
        return port(*args, **kwargs)
    raise Denied("DENIED")


class Authority:
    """One authenticated launch. The provider owns atomic nonce consumption."""

    def __init__(
        self,
        profiles: tuple[Profile, ...],
        alias: str,
        launch: Launch,
        confirmed: bool,
        provider: Provider,
    ):
        _require(
            type(profiles) is tuple
            and type(launch) is Launch
            and confirmed is True
            and len(profiles) == 1
            and type(profiles[0]) is Profile
            and _name(alias)
            and profiles[0].alias == alias
        )
        self._profile = profiles[0]
        _validate(self._profile, launch)
        self._launch = launch
        self._provider = provider
        self._closed = False
        self._last = 0
        self._observed = 0
        self._expires = launch.expires
        self._status = "READY"
        self._generation = 0
        self._seen: set[str] = set()
        self._samples: set[str] = set()
        self._review = ""
        self._published = ""
        self._turn: Turn | None = None
        self._steps: tuple[tuple[str, str], ...] = ()
        self._worker = ""
        self._observation = 0
        self._permit: Receipt | None = None
        self._uncertain: Event | None = None
        self._publication: Event | None = None
        self._busy = False
        self._denials = 0
        first = self._verify()
        self._rights = first.rights
        self._expires = min(launch.expires, self._last + self.profile.lifetime_ms)
        consumed = _call(provider.consume, launch)
        _require(consumed is True)
        self.check(first.rights, first.worker)

    @property
    def profile(self) -> Profile:
        return self._profile

    @property
    def expires(self) -> int:
        return self._expires

    def revoke(self) -> None:
        if not self._closed:
            self._stop("DENIED")

    def _verify(self) -> Decision:
        _require(not self._closed)
        try:
            current = _call(self._provider.current)
            now = _call(self._provider.clock)
            p = self.profile
            _require(
                not self._closed
                and type(now) is int
                and self._last <= now < self.expires
            )
            self._last = now
            _require(
                type(current.observed) is int
                and type(current) is Decision
                and self._observed <= current.observed <= now
                and now - current.observed < p.freshness_ms
            )
            _require(
                type(current.launch) is Launch
                and _number(current.launch.expires)
                and current.launch == self._launch
                and current.runtime == p.runtime
                and _name(current.worker)
            )
            for actual, expected in (
                (current.policy_revision, p.policy_revision),
                (current.credential_revision, p.credential_revision),
                (current.mapping_revision, p.mapping_revision),
            ):
                _require(type(actual) is int and actual == expected)
            _require(_rights(current.rights, frozenset(p.rights)))
            self._observed = current.observed
            return current
        except (Denied, AttributeError, TypeError):
            self.revoke()
            raise Denied("DENIED") from None

    def check(self, rights: tuple[str, ...], worker: str) -> None:
        current = self._verify()
        if (
            current.rights != self._rights
            or current.worker != worker
            or not _rights(rights, frozenset(current.rights))
        ):
            self.revoke()
            raise Denied("DENIED")

    @property
    def generation(self) -> int:
        return self._generation

    @property
    def status(self) -> str:
        return self._status

    @property
    def denials(self) -> int:
        return self._denials

    @contextmanager
    def _serial(self) -> Iterator[None]:
        _require(not self._busy and not self._closed)
        self._busy = True
        try:
            yield
        except Denied:
            self._denials = min(64, self._denials + 1)
            raise
        finally:
            self._busy = False

    def begin(
        self,
        key: str,
        action: str,
        worker: str,
        snapshot: str = "",
        *,
        total: bool = False,
        compare: bool = False,
        previous: str = "",
    ) -> Turn:
        with self._serial():
            _require(
                self.status in ("READY", "CANCELLED")
                and _name(key)
                and key not in self._seen
                and len(self._seen) < 64
                and _name(action)
                and action in _OPERATIONS
                and _name(worker)
            )
            _require(
                type(total) is bool
                and type(compare) is bool
                and (not total or action == "preview")
                and (not compare or action == "refresh")
            )
            _require(
                type(snapshot) is str
                and (
                    snapshot == ""
                    if action in ("test", "discover")
                    else _name(snapshot)
                )
            )
            if action in ("page", "approve"):
                _require(snapshot == self._review)
            _require(
                type(previous) is str
                and (
                    previous == self._published and _name(previous)
                    if action == "refresh"
                    else previous == ""
                )
            )
            if action in _READS:
                _require(snapshot == self._published)
            rights = (
                _OPERATIONS[action]
                + (("count",) if total else ())
                + (("compare",) if compare else ())
            )
            try:
                start = _call(self._provider.clock)
                _require(
                    type(start) is int and self._last <= start and not self._closed
                )
            except Denied:
                self.revoke()
                raise Denied("DENIED") from None
            self._last = start
            _require(key not in self._seen and len(self._seen) < 64)
            deadline = (
                min(self.expires, start + (5000 if action in _READS else 9000)) - 1000
            )
            self._seen.add(key)
            self._turn = Turn(
                self._launch,
                key,
                action,
                self.generation,
                snapshot,
                rights,
                deadline,
                previous,
            )
            self._worker = worker
            self._observation = 1
            self._steps = _OBSERVATION
            if action in (*_READS, "approve"):
                self._steps += _OBSERVATION
            if action == "approve":
                self._steps += (("publish", "controller"),)
            if action in ("approve", "preview", "refresh"):
                self._review = ""
            self._steps += (("release", "browser"),)
            self._status = "ACTIVE"
            self._check_turn(self._turn)
            return self._turn

    def _check_turn(self, turn: Turn) -> None:
        self.check(turn.rights, self._worker)
        _require(self.status == "ACTIVE" and self._turn is turn)
        if self._last >= turn.deadline:
            self.cancel()
            raise Denied("DENIED")

    def _proof(self, turn: Turn, stage: str) -> bool:
        try:
            return _call(self._provider.proof, turn, self._worker, stage) is True
        except Denied:
            return False

    def _stop(self, status: str) -> None:
        self._closed = True
        self._permit = None
        self._status = status
        self._review = self._published = ""

    def _commit(self, event: Event, failure: str) -> Receipt:
        try:
            receipt = _call(self._provider.commit, event)
            _require(type(receipt) is Receipt and receipt.event is event)
            return receipt
        except Denied:
            self._uncertain = event
            self._stop(failure)
            raise Denied("DENIED") from None

    def admit(
        self,
        turn: Turn,
        phase: str,
        recipient: str,
        worker: str,
        *,
        samples: tuple[str, ...] = (),
        observed: str = "",
    ) -> Receipt:
        with self._serial():
            _require(
                self._turn is turn
                and self.status == "ACTIVE"
                and self._permit is None
                and _name(phase)
                and _name(recipient)
                and _name(worker)
                and (phase, recipient) == self._steps[0]
            )
            if phase == "credential" and self._observation == 2:
                _require(worker != self._worker)
                self._worker = worker
            _require(worker == self._worker)
            result = phase == "result"
            if type(observed) is not str or observed != (
                turn.snapshot if result else ""
            ):
                self.cancel()
                raise Denied("DENIED")
            _require(
                type(samples) is tuple
                and len(samples) <= 2
                and all(_name(s) for s in samples)
                and len(set(samples)) == len(samples)
                and len(self._samples.union(samples)) <= 3
                and (not samples or (result and turn.action in ("preview", "page")))
            )
            self._check_turn(turn)
            if phase in ("result", "accept"):
                if not self._proof(turn, "rollback" if result else "disposed"):
                    self._stop("CLEANUP_UNCONFIRMED")
                    raise Denied("DENIED")
                self._check_turn(turn)
            event = Event(
                turn,
                phase,
                recipient,
                worker,
                self.generation,
                self._observation,
                samples,
            )
            if phase == "publish":
                self._publication = event
            receipt = self._commit(event, "UNCONFIRMED")
            self._samples.update(samples)
            self._check_turn(turn)
            self._permit = receipt
            return receipt

    def send(
        self, permit: Receipt, recipient: str, sink: Callable[[Event], None]
    ) -> None:
        """Consume before a nonblocking, recipient-bound handoff."""
        with self._serial():
            _require(
                type(permit) is Receipt
                and permit is self._permit
                and _name(recipient)
                and permit.event.recipient == recipient
            )
            event = permit.event
            turn = event.turn
            self._check_turn(turn)
            self._permit = None
            self._steps = self._steps[1:]
            try:
                _call(sink, event)
            except Denied:
                self._stop("UNCONFIRMED")
                raise Denied("DENIED") from None
            _require(self.status == "ACTIVE" and not self._closed)
            if event.phase == "publish":
                self._generation += 1
                self._published = turn.snapshot
                self._publication = None
            if not self._steps:
                if turn.action in ("preview", "refresh"):
                    self._review = turn.snapshot
                self._status = "READY"
            elif self._steps[0][0] == "credential":
                self._observation += 1

    def cancel(self, key: str | None = None) -> None:
        if key is not None and (self._turn is None or key != self._turn.key):
            _require(_name(key) and len(self._seen) < 64)
            self._seen.add(key)
            return
        _require(self.status == "ACTIVE")
        if self._publication is not None:
            self._uncertain = self._publication
            self._stop("UNCONFIRMED")
            return
        self._permit = None
        self._status = "DRAINING"

    def _disposed(self, turn: Turn) -> bool:
        def timely() -> bool:
            try:
                now = _call(self._provider.clock)
            except Denied:
                return False
            if type(now) is not int or not self._last <= now <= turn.deadline + 1000:
                return False
            self._last = now
            return True

        return timely() and self._proof(turn, "disposed") and timely()

    def finish_cancel(self) -> None:
        with self._serial():
            turn = self._turn
            if turn is None or self.status != "DRAINING":
                raise Denied("DENIED")
            if self._disposed(turn) and self.status == "DRAINING":
                self._status = "CANCELLED"
            else:
                self._stop("CLEANUP_UNCONFIRMED")

    def withdraw(self) -> None:
        if self._closed:
            return
        active = self._turn if self.status in ("ACTIVE", "DRAINING") else None
        self._stop("WITHDRAWAL_UNCONFIRMED")
        turn = Turn(
            self._launch, "withdraw", "withdraw", self.generation, "", (), self.expires
        )
        try:
            self._commit(
                Event(turn, "retire", "controller", self._worker, self.generation, 0),
                "WITHDRAWAL_UNCONFIRMED",
            )
        except Denied:
            return
        self._generation += 1
        self._status = (
            "WITHDRAWN"
            if active is None or self._disposed(active)
            else "CLEANUP_UNCONFIRMED"
        )

    def reconcile(self) -> bool:
        if self._uncertain is None:
            raise Denied("DENIED")
        outcome = _call(self._provider.outcome, self._uncertain)
        _require(type(outcome) is bool)
        return outcome


@dataclass(frozen=True, slots=True)
class Projection:
    columns: tuple[str, ...]
    view: str
    key: str
    direction: str
    limit: int


_PROJECTIONS = {
    "notes": Projection(
        ("record_id", "note"), "reporting.public_notes", "record_id", "ASC", 5
    ),
    "notes-area": Projection(
        ("record_id", "note", "area"), "reporting.public_notes", "record_id", "ASC", 5
    ),
}


def projection(name: str, raw: object, params: object) -> Projection:
    """Parse private driver bytes. No execution or driver translation."""
    _require(_name(name) and name in _PROJECTIONS)
    if type(raw) is not bytes or type(params) is not tuple:
        raise Denied("DENIED")
    _require(len(raw) <= 96 and raw.isascii())
    _require(len(params) == 1 and type(params[0]) is int)
    tokens = raw.decode("ascii").split(" ")
    _require(len(tokens) in (11, 12) and tokens[0] == "SELECT")
    fields = tokens[1:-8]
    source, view, order, by, key, direction, limit, placeholder = tokens[-8:]
    _require(
        (source, order, by, limit, placeholder)
        == ("FROM", "ORDER", "BY", "LIMIT", "%s")
    )
    _require(all(field.endswith(",") for field in fields[:-1]))
    columns = tuple(field[:-1] for field in fields[:-1]) + (fields[-1],)
    tree = Projection(columns, view, key, direction, params[0])
    _require(tree == _PROJECTIONS[name])
    return tree
