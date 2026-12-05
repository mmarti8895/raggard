Proposed design: `RG-P0-DEPS-05`, evaluation only; requirement references CORE-009, CORE-011, CORE-012 and HUB-024. No implementation or experiments performed.

**Caller’s view**

New commands would expose named, reviewed suites:

```sh
python3 -I -B evaluation/dependencies/qualification/run.py \
  native --inputs retained-inputs.json --evidence-dir /tmp/rg-native-05

python3 -I -B evaluation/dependencies/qualification/run.py \
  postgres --inputs retained-inputs.json --evidence-dir /tmp/rg-postgres-05

python3 -I -B evaluation/dependencies/qualification/run.py \
  containment --inputs retained-inputs.json --evidence-dir /tmp/rg-containment-05
```

`retained-inputs.json` identifies exact archives, extracted root, wheels, source manifest and candidate interpreter. It contains no executable commands or credentials. PostgreSQL inputs additionally identify the owned disposable database configuration.

Each invocation requires a new output directory and returns an evidence manifest plus per-case raw stdout/stderr. Exit 0 means every specified experiment and control produced its expected observation; it does **not** mean dependency acceptance. Unresolved notices, reproduced upstream defects and incomplete containment claims remain explicit findings.

**Grounding and problem**

Existing `wheel_artifacts/inspect_python_artifacts.py` verifies selected wheel bytes, metadata, RECORD and notices without imports. Its native-member enumeration deliberately stops short of native closure.

`dspy_cache/runner.py` already models scenarios, fresh subprocesses, clean environments, timeouts and exact expected failure checks. `test_dspy_cache.py` owns source verification and behavioral observations; `summarize_trace.py` owns narrow syscall classification.

`test_postgres_namespace.py` verifies versions and private sockets, executes its namespace matrix, and emits environment/result records. Server provisioning remains recorded outside that fixture.

The new work should preserve those completed experiments and add separate qualification evidence.

**Shape and boundaries**

Use a declarative Python case table and a small shared runner, without a plugin system:

```python
@dataclass(frozen=True)
class CaseSpec:
    id: str
    requirements: tuple[str, ...]
    argv: tuple[str, ...]
    expected: ExpectedObservation
    limits: ProcessLimits

def run_suite(spec: SuiteSpec, destination: Path) -> SuiteEvidence: ...
```

`ExpectedObservation` contains the exact exit code, result status, required check IDs and optional expected failing check. It cannot contain an arbitrary expression, shell fragment or “any failure” predicate.

Evidence records contain:

- `RunIdentity`: task, suite/case IDs, UTC time, interpreter, tool versions, runner/fixture/manifest hashes.
- `ArtifactIdentity`: logical identity, path, bytes, expected and observed SHA-256.
- `ProcessObservation`: argv, sanitized environment, duration, limits, exit/signal/timeout, raw output paths and hashes.
- `CheckObservation`: stable check ID, expected value, observed value, supporting record references.
- `Outcome`: matched expectation, behavioral mismatch, setup failure or incomplete evidence.
- `Finding`: observed issue, scope, limitations and qualification decision explicitly withheld.

These separate experiment success from dependency fitness, per `principle-model-the-domain`.

The shared runner owns new-directory creation, sequential execution, bounded output capture, process-group cleanup, envelope validation and atomic evidence writes. It rejects duplicate/missing cases and treats malformed output, signals and timeouts as setup failures by default. Partial evidence survives interruption.

Three domain modules own case declarations and their fixture semantics: native inventory, PostgreSQL lifecycle, and cache/containment. PostgreSQL alone owns server startup/readiness/cleanup; containment alone owns namespace setup and verification. Neither lifecycle belongs in a generic hook framework.

Shared mechanics are justified because three new suites repeat evidence integrity and failure classification. Keep that module limited to the new suites; do not migrate completed scripts merely for consistency. One invocation hides recording complexity while callers still choose the experiment and retained inputs.

**Behavioral controls**

Native inventory reads exact `.deb` metadata/content and safe wheel members, hashes copyright files, and parses ELF `DT_NEEDED` with bounded read-only tools. Record SONAME resolution through inspected host/package metadata, never `ldd` or binary loading. Dynamic edges, static/vendor uncertainty and missing license text are separate fields. Tests use tiny synthetic fixtures: valid dependency/notice; missing dependency; blank/omitted notice; wrong hash; unsafe archive member; malformed ELF output. Green collection must retain unresolved findings rather than erase them.

PostgreSQL verifies psycopg 3.3.9, pool 3.3.3, libpq/server 16.15 and Unix-only connectivity. Prepared-statement cases use fixed repetitions of empty and failing queries, record counts before/after, and execute successful maintenance queries after errors. Regular preparation proves count observability; `prepare_threshold=None` supplies the zero-growth control. Observed growth on the unchanged candidate is a finding, not a harness failure.

Pool cases establish callback-entry barriers before cancellation, then inspect cancellation propagation and explicit close. A healthy close is the positive control. A timeout alone cannot prove swallowed cancellation.

Tenant-reset cases force a one-connection pool, record backend PID reuse, set a synthetic tenant GUC, and inspect the next checkout. No-reset must expose the synthetic prior value; reset must remove it after normal return, error and cancellation. This qualifies reset behavior, not authorization or RLS.

Containment first verifies namespace identities and mounted boundaries. Harmless controls prove a synthetic local listener and canary file are reachable outside the boundary; equivalent isolated probes must fail while allowed scratch operations succeed. Python hooks and native subprocess probes remain separate evidence classes. Cache source scanning records unresolved dynamic-import/reflection paths; finding only two direct imports never closes reachability.

**Tradeoffs and rejected alternative**

We accept a small shared evidence dependency for consistent classification and cleanup. Domain logic remains duplicated where meanings differ.

Reject one generic YAML workflow engine: it would expose lifecycle ordering, assertion syntax and cleanup policy to every caller, creating a larger interface and a new interpreter to qualify. Independent standalone scripts are viable but duplicate failure-classification rules.

Synthesis remains the lead’s decision. First implementation step: failing runner tests for missing controls, truncated output, unexpected errors, timeout classification and partial-evidence retention, followed by domain fixture controls.
