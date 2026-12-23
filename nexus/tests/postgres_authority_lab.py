"""Offline preflight for a trusted supervisor. No launcher, loader or database."""

if __name__ == "__main__":
    raise SystemExit(4)
else:
    import json
    import re
    from contextlib import suppress
    from dataclasses import astuple, dataclass, fields
    from hashlib import sha256
    from threading import Lock
    from typing import Protocol

    from nexus import postgres_authority as pg
    from nexus.postgres_authority import _call, _name, _require


@dataclass(frozen=True, slots=True)
class Member:
    name: str
    digest: str
    target: str = ""


@dataclass(frozen=True, slots=True)
class Inputs:
    runner: str
    root: str
    owner: str
    members: tuple[Member, ...]

    def digest(self) -> str:
        return sha256(
            json.dumps(astuple(self), separators=(",", ":")).encode()
        ).hexdigest()


@dataclass(frozen=True, slots=True)
class Limits:
    bootstrap_ms: int
    cleanup_ms: int
    cpu_ms: int
    rss_bytes: int
    disk_bytes: int
    pipe_bytes: int
    metadata_bytes: int
    queue: int
    workers: int
    freshness_ms: int
    interrupt_ms: int
    audit_bytes: int
    retention_ms: int

    def digest(self) -> str:
        return sha256(
            json.dumps(astuple(self), separators=(",", ":")).encode()
        ).hexdigest()


@dataclass(frozen=True, slots=True)
class Usage:
    cpu_ms: int
    rss_bytes: int
    disk_bytes: int
    pipe_bytes: int
    metadata_bytes: int
    queue: int
    workers: int
    audit_bytes: int


@dataclass(frozen=True, slots=True)
class Request:
    profile: pg.Profile
    launch: pg.Launch
    inputs: Inputs
    limits: Limits


@dataclass(frozen=True, slots=True)
class Snapshot:
    inputs: Inputs
    launch: pg.Launch
    observed: int
    root_mode: int
    interpreter: str
    flags: tuple[str, ...]
    implementation: str
    library: str
    version: int
    protected_parents: bool
    read_only: bool
    independent_owner: bool
    stable: bool
    clean_loader: bool
    dependencies_verified: bool
    storage_isolated: bool
    watchdog: bool
    connections: int
    clusters: int
    usage: Usage


@dataclass(frozen=True, slots=True)
class Disposal:
    launch: pg.Launch
    root: str
    observer: str
    remaining: int
    observed: int
    challenge: object


class RootGate:
    """Shared by every adapter for one root for the supervisor owner's lifetime."""

    def __init__(self, root: str):
        self.root = root
        self.lock = Lock()


class Supervisor(pg.Provider, Protocol):
    gate: RootGate

    def quarantine(self, launch: pg.Launch, root: str) -> None:
        """Synchronously block reuse under the supervisor lock, without touching assets."""
        ...

    def reserve(self, launch: pg.Launch, root: str, deadline: int) -> bool:
        """Atomically consume the nonce and exclude occupied or uncertain roots."""
        ...

    def release(self, proof: Disposal, deadline: int) -> bool:
        """Clear only this reservation before deadline with independent proof."""
        ...

    def inspect(self, launch: pg.Launch, deadline: int) -> Snapshot: ...
    def dispose(self, launch: pg.Launch, deadline: int) -> None: ...
    def confirm_empty(
        self, launch: pg.Launch, deadline: int, challenge: object
    ) -> Disposal: ...


_LIB = "native/usr/lib/x86_64-linux-gnu/libpq.so"
_LINKS = {
    _LIB: "libpq.so.5",
    _LIB + ".5": "libpq.so.5.16",
    "native/usr/share/doc/postgresql-16/README.Debian.gz": "../postgresql-common/README.Debian.gz",
}
_NATIVE = (
    {"native/usr/lib/postgresql/16/bin/" + name for name in ("postgres", "initdb")}
    | set(_LINKS)
    | {_LIB + ".5.16"}
)
_GROUPS = {
    "host/usr/bin/python3.12",
    "host/usr/bin/dpkg-deb",
    "host/loader",
    "host/libraries",
    "host/stdlib",
    "nexus/postgres_authority.py",
    "nexus/tests/postgres_authority_lab.py",
    "wheels/psycopg",
    "wheels/psycopg-pool",
    "wheels/typing-extensions",
    "evaluation/dependencies/postgres.lock",
    "archives/postgresql-16",
    "archives/postgresql-client-16",
    "archives/libpq5",
    "python/psycopg",
    "python/typing-extensions",
    "proof/wsl-29",
    "proof/portability-45",
    "proof/sbom",
    "proof/advisories",
    "proof/licenses",
}


def _inventory(inputs: Inputs) -> None:
    _require(
        type(inputs) is Inputs
        and all(_name(k) for k in (inputs.runner, inputs.root, inputs.owner))
    )
    _require(
        inputs.owner != inputs.runner
        and type(inputs.members) is tuple
        and len(inputs.members) == 1945 + len(_GROUPS)
    )
    names: set[str] = set()
    for item in inputs.members:
        _require(
            type(item) is Member
            and type(item.name) is str
            and type(item.target) is str
            and type(item.digest) is str
        )
        name = item.name
        _require(
            0 < len(name) <= 512
            and name not in names
            and (name in _GROUPS or name.startswith("native/"))
        )
        _require(
            all(
                part not in ("", ".", "..") and re.fullmatch(r"[A-Za-z0-9_.+@-]+", part)
                for part in name.split("/")
            )
        )
        names.add(name)
        if name in _LINKS:
            _require(item.target == _LINKS[name] and item.digest == "")
        else:
            _require(
                item.target == ""
                and re.fullmatch("[0-9a-f]{64}", item.digest) is not None
            )
    _require(_GROUPS.union(_NATIVE) <= names)
    for name in names:
        _require(
            all(name[:i] not in names for i, char in enumerate(name) if char == "/")
        )


class _Run:
    """One monotone timeline for approval, observation and disposal."""

    def __init__(self, supervisor: Supervisor, request: Request):
        self.source = supervisor
        self.gate = supervisor.gate
        self.request = request
        self.last = 0
        self.observed = 0
        self.reserved: bool | None = False
        self.cutoff = 0
        self.commit = supervisor.commit
        self.proof = supervisor.proof
        self.outcome = supervisor.outcome

    def time(self) -> int:
        now = _call(self.source.clock)
        _require(type(now) is int and self.last <= now < 2**63)
        self.last = now
        return now

    def current(self) -> pg.Decision:
        decision = self.source.current()
        _require(decision.worker == self.request.inputs.runner)
        self.observed = decision.observed
        return decision

    def clock(self) -> int:
        now = self.time()
        _require(
            type(self.observed) is int
            and 0 <= now - self.observed < self.request.limits.freshness_ms
        )
        return now

    def consume(self, launch: pg.Launch) -> bool:
        _require(self.last < self.cutoff)
        _require(
            self.gate.root == self.request.inputs.root
            and self.gate.lock.acquire(blocking=False)
        )
        self.reserved = None
        result = self.source.reserve(launch, self.request.inputs.root, self.cutoff)
        _require(type(result) is bool)
        self.reserved = result
        if not result:
            self.gate.lock.release()
        return result


def _validate(request: Request) -> None:
    p = request.profile
    limits = request.limits
    _require(
        type(p) is pg.Profile and p.purpose == "preflight" and p.rights == ("test",)
    )
    _require(
        type(limits) is Limits
        and all(type(n) is int and 0 < n < 2**63 for n in astuple(limits))
    )
    _require(
        limits.interrupt_ms <= limits.cleanup_ms < limits.bootstrap_ms <= p.lifetime_ms
        and limits.freshness_ms <= p.freshness_ms
        and limits.workers == 1
        and limits.queue == 1
    )
    _inventory(request.inputs)
    _require(p.disposal_owner not in (request.inputs.runner, request.inputs.owner))
    _require(p.limits == limits.digest() and p.runtime == request.inputs.digest())
    _require(type(request.launch) is pg.Launch and type(request.launch.expires) is int)


def _inspect(request: Request, snapshot: Snapshot, start: int, now: int) -> None:
    _require(
        type(snapshot) is Snapshot
        and type(snapshot.launch) is pg.Launch
        and type(snapshot.launch.expires) is int
        and snapshot.launch == request.launch
    )
    _require(
        type(snapshot.observed) is int
        and start <= snapshot.observed
        and 0 <= now - snapshot.observed < request.limits.freshness_ms
    )
    _require(type(snapshot.root_mode) is int and snapshot.root_mode == 0o500)
    _require(
        all(
            proof is True
            for proof in (
                snapshot.protected_parents,
                snapshot.independent_owner,
                snapshot.read_only,
                snapshot.stable,
                snapshot.clean_loader,
                snapshot.dependencies_verified,
                snapshot.storage_isolated,
                snapshot.watchdog,
            )
        )
    )
    _require(
        snapshot.interpreter == "/usr/bin/python3.12"
        and snapshot.flags == ("-I", "-S", "-B")
        and snapshot.implementation == "python"
        and snapshot.library == _LIB + ".5.16"
        and type(snapshot.version) is int
        and snapshot.version == 160016
    )
    _require(
        all(
            type(count) is int and count == 0
            for count in (snapshot.connections, snapshot.clusters)
        )
    )
    _require(type(snapshot.usage) is Usage)
    for field in fields(Usage):
        used = getattr(snapshot.usage, field.name)
        _require(type(used) is int and 0 <= used <= getattr(request.limits, field.name))
    _inventory(snapshot.inputs)
    _require(snapshot.inputs == request.inputs)


def _cleanup(channel: _Run, deadline: int) -> bool:
    request = channel.request
    supervisor = channel.source
    launch = request.launch
    deadline = min(deadline, channel.last + request.limits.cleanup_ms)
    try:
        _call(supervisor.dispose, launch, deadline)
        disposed_at = channel.time()
    except pg.Denied:
        disposed_at = None
    try:
        challenge = object()
        proof = _call(supervisor.confirm_empty, launch, deadline, challenge)
        now = channel.time()
        _require(
            disposed_at is not None
            and now <= deadline
            and type(proof) is Disposal
            and proof.challenge is challenge
            and type(proof.observed) is int
            and disposed_at <= proof.observed <= now
            and now - proof.observed < request.limits.freshness_ms
            and type(proof.remaining) is int
            and type(proof.launch) is pg.Launch
            and type(proof.launch.expires) is int
            and proof
            == Disposal(
                launch,
                request.inputs.root,
                request.profile.disposal_owner,
                0,
                proof.observed,
                challenge,
            )
        )
        return (
            _call(supervisor.release, proof, deadline) is True
            and channel.time() <= deadline
        )
    except pg.Denied:
        return False


def preflight(request: Request, supervisor: Supervisor | None) -> str:
    """Check one private observation. No credential or database capability is returned."""
    if supervisor is None or type(request) is not Request:
        return "DENIED"
    try:
        channel = _Run(supervisor, request)
        start = channel.time()
        _validate(request)
        deadline = min(start + request.limits.bootstrap_ms, request.launch.expires)
        cutoff = deadline - request.limits.cleanup_ms
        _require(start < cutoff)
        channel.cutoff = cutoff
        try:
            p = request.profile
            auth = pg.Authority((p,), p.alias, request.launch, True, channel)
            auth.check(("test",), request.inputs.runner)
            dispatch = channel.clock()
            _require(dispatch < cutoff)
            snapshot = _call(supervisor.inspect, request.launch, cutoff)
            now = channel.time()
            _require(now < cutoff)
            auth.check(("test",), request.inputs.runner)
            _inspect(request, snapshot, dispatch, now)
            now = channel.time()
            _require(now < cutoff)
        except pg.Denied:
            snapshot = None
        finally:
            empty = channel.reserved is False or (
                channel.reserved is True and _cleanup(channel, deadline)
            )
        if not empty:
            with suppress(pg.Denied):
                _call(supervisor.quarantine, request.launch, request.inputs.root)
            return "CLEANUP_UNCONFIRMED"
        if channel.reserved:
            channel.gate.lock.release()
        if snapshot is None:
            return "DENIED"
        auth.check(("test",), request.inputs.runner)
        finished = channel.clock()
        _require(
            finished < deadline
            and finished - snapshot.observed < request.limits.freshness_ms
        )
        return "CHECKED"
    except (pg.Denied, TypeError, AttributeError, ValueError):
        return "DENIED"
