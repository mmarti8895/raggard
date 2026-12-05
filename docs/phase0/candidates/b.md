# Candidate B: Immutable plans, scoped execution

Task: RG-P0-B. Status: design candidate, not an approved implementation architecture.
Dependencies: both PRDs, AGENTS.md, parent Phase 0 architecture arena. Scope: complete system shape with emphasis on declarative nodes, composition, resource integration and isolation. Non-goals: production code, runtime trials, dependency selection, deployment, requirements edits. Acceptance: distinctive usage-first contract sketch, complete PRD inspection, explicit policy/budget/recovery semantics, replaceable platform boundary and honest evidence. Repository ownership: read-only; this artifact is the only file written by this runner.

Architect phase record: Ground complete; Sketch complete; Agree reserved for parent synthesis/user gate; Implement out of scope; Scrap available if independent review disproves the shape. This runner uses the architect skill within the parent's arena and starts no further agents.

## Problem

Raggard must make specialization an execution input, not a mutation of the engine. The two PRDs require source reuse, independently versioned nodes, explicit workflow handoffs, revocation during execution and human approvals while retaining a generic query surface. There is no application implementation to preserve: the inspected repository contains README, both PRDs, AGENTS, Phase 0 status and toolchain notes. Platform choice remains blocked on the mandatory executed bake-off. A design that hardcodes separate custom orchestration services for every feature would make wholesale platform adoption difficult; a design that delegates authority to a platform would weaken Raggard's invariants.

## Usage (caller's view)

These examples describe proposed Raggard domain APIs, not upstream library calls. Identity is established by client authentication; no request accepts a tenant ID, principal, effective scope, privilege grant or arbitrary plan. Exported plan inspection is read-only and redacted. The client connects once, then has three meaningful operations: submit a typed invocation, inspect a run, cancel a run. Control-plane clients additionally have lifecycle operations guarded by separate roles.

```python
from raggard import Client, Query, NodeCall, WorkflowCall, Limits

client = Client(connection=authenticated_connection)

# Generic engine: node publication must not alter this request's config/envelope.
result = await client.run(Query(
    text="Where is credential redaction implemented?",
    sources=("repo-123",), answer_mode="grounded_answer",
    limits=Limits(tool_calls=10, timeout_ms=15_000),
))
assert result.evidence[0].source_version is not None

# Explicit specialization: exact version or an authorized active alias.
analysis = await client.run(NodeCall(
    node="security.threat-analysis", version="1.2.0",
    inputs={"event_id": "synthetic-event-123"},
    limits=Limits(tool_calls=8),
))
# result carries node/binding/config hashes; no provider/session object leaks.

# Long-lived composition: accepted immediately, resumable without a live worker.
ticket = await client.submit(WorkflowCall(
    workflow="security.review", version="1.0.0",
    inputs={"event_id": "synthetic-event-123"},
), idempotency_key="review-synthetic-event-123-v1")
state = await client.status(ticket.run_id)
# state.status may be awaiting_approval; that is not an adjudication decision.
await client.cancel(ticket.run_id, expected_revision=state.revision)
```

An authorized human can publish a tested node or record a decision without gaining source mutation tools:

```python
from raggard import AdminClient, Publication, HumanDecision

admin = AdminClient(connection=authenticated_reviewer_connection)
receipt = await admin.publish_node(Publication(
    node="security.threat-analysis", version="1.2.0",
    reviewed_package_hash=package_hash, test_run_id=test_run_id,
    expected_active_revision=7,
), idempotency_key="publish-reviewed-1.2.0")

decision = await admin.decide(HumanDecision(
    approval_id=approval_id, proposal_hash=proposal_hash,
    expected_revision=2, outcome="approve", reason="Reviewed evidence",
    expires_at=approved_expiry,
), idempotency_key="human-decision-123")
# This records governance state; it never executes a recommended production action.
```

## Shape

Compile each invocation into an immutable, content-addressed execution plan. A small interpreter executes its typed operations with run-local state. The plan specifies reviewed instruction hashes, pinned node/workflow/binding/schema/model revisions, allowed operation kinds, evidence requirements and control-flow structure. It does **not** contain permanent authority, credentials or permission to execute after revocation. A private run capability supplies the current authorization gate, atomic budget ledger and scoped storage access on every operation.

The interpreter supports query, node and DAG execution through the same operations, rather than callers coordinating router, memory, retriever, reasoner and workflow services. Runtime adapters implement typed operations or a certified plan segment beneath Raggard's policy boundary. A thin native interpreter is a candidate adapter, not a foregone decision to build an orchestration platform. If a platform passes the wholesale-adoption gates, its adapter may execute the plan while Raggard retains policy, evidence and acceptance ownership; its native planner may propose operations but may never bypass the broker.

Types encode distinction between reviewed configuration, untrusted input, proposed actions, human decisions, verified evidence and current authorization (per `encode-lessons-in-structure`). Frozen plan values prevent accidental shared prompt mutation; typed boundaries, restricted capabilities and process/database isolation enforce security because Python immutability alone is not a security boundary. Parse JSON/HTTP/MCP at entry; deterministic compilation and schema checks own validity (per `boundary-discipline`). No feature-specific runtime prompt registry exists. One canonical authority function owns effective permission calculation; consumers ask it to authorize their own action, rather than reimplementing policy.

Interface depth is intentionally high: clients submit an intent and obtain an evidence envelope or run ticket. They do not coordinate publication resolution, policy freshness, lease recovery, budget reservation or platform retries. Exposed version pins, limits and statuses are meaningful user decisions. Three conceptual boundaries describe a run: entry/plan compilation, scoped interpreter, adapter/evidence storage. Compilation and interpretation are different responsibilities within one execution module, not separate services or a chain of trivial wrappers (per `minimize-reader-load`).

## Synthesis decision

Pending parent arena evaluation. Candidate B proposes the immutable plan/interpreter as its defining architectural choice. Do not report this candidate as selected or claim it passed an independent review.

## Tradeoffs accepted

- We accept a small versioned plan format and validator in exchange for reproducible execution configuration, inspectable boundaries and substitutable native/platform runtimes.
- We accept PostgreSQL contention on a root budget row in exchange for correct shared limits at the proposed single-server load. No distributed counter service is required.
- We accept configuration reproducibility without byte-identical live answers in exchange for live authoritative resources; every non-replayable read is labeled.
- We accept explicit node selection and constrained DAGs in exchange for auditable scope; automatic selection and bounded loops remain P1.
- We accept reauthorization on every access in exchange for revocation semantics; cached plans never cache authorization decisions indefinitely.
- We accept partial results and fail-closed execution when ACL freshness or provider pricing is unknown in exchange for preserving policy and budget boundaries.

## Alternatives considered

1. Direct feature services (`NodeService -> Router -> Retriever/Reasoner/Memory`, separate `WorkflowService`): hides individual mechanisms but makes callers or workflow code coordinate retries, evidence checks, budgets and checkpoints across separate orchestration paths. Loses to a shared execution specification with one guarded dispatch path; retain deep resource and governance modules, not one giant interpreter containing their rules.
2. Full platform SDK as public API: hides more execution mechanics but exposes platform IDs, sessions, schemas and lifecycle assumptions to every caller. It cannot meet replaceability and governance requirements without a stable Raggard contract. Wholesale *internal* adoption remains allowed after evidence, rather than being rejected a priori.
3. Event-sourced distributed workflow engine: durable event replay can hide crash recovery, but introduces services and operational requirements disproportionate to the single-server target. PostgreSQL state transitions with transactional outbox and append-only audit suffice initially; do not build a bespoke general event-sourcing framework.
4. Global prompt plus dynamic node plugins: short public interface conceals no defensible scope boundary. It violates unchanged generic context, declarative-only nodes, least privilege and independent versioning; reject outright.

## Open questions and risks

- Can RAGFlow or TrustGraph execute approved plan segments with operation-level policy, budget and evidence hooks, or must its allowed role be reduced to ingestion/retrieval? Only the required bake-off can answer.
- Which package versions and licenses satisfy compatibility, redistribution and security gates? PRD version claims are unverified inputs here, not current upstream evidence.
- What identity provider, residency restrictions, retention and approval hierarchy apply to production? Supply policy adapters/configuration after owner decisions; no permissive fallback.
- Is an isolated worker plus OS restrictions sufficient for the chosen tenancy model, or must WASM/microVM isolation gate recursive execution? Keep recursion disabled until adversarial tests and threat review settle this.
- Do provider APIs expose trustworthy usage bounds and idempotency? Where they do not, reserve conservatively, charge ambiguous attempts and report billing uncertainty.
- Can the plan format stay small as integrations grow? If it becomes an arbitrary scripting language or duplicates a selected platform's complete runtime, reduce it to semantic operation contracts and redesign.

## Next implementation step

After architecture approval and the mandated executed bake-off, write failing contract tests for a generic invocation and two mutually isolated node invocations against a fixture operation adapter, including publication rollback, live revocation, concurrent budget reservation and crash recovery.

## Contract sketch derived from usage

The following is descriptive Python-like notation, not an executable implementation. Referenced names are domain value types; `...` denotes unspecified representation, and method bodies are deliberately unimplemented. No framework or upstream SDK types cross these contracts.

```python
Invocation = Query | NodeCall | WorkflowCall

@dataclass(frozen=True)
class Limits:
    tool_calls: int | None = None
    model_calls: int | None = None
    timeout_ms: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_microusd: int | None = None
    recursive_depth: int | None = None
    # None means inherit ceiling, not unlimited. Values may only reduce limits.

@dataclass(frozen=True)
class NodeManifest:
    key: NodeVersionKey                 # tenant-owned ID + exact semantic version
    manifest_schema: SchemaVersion
    core_compatibility: VersionRange
    input_schema: SchemaRef
    output_schema: SchemaRef
    instructions: ReviewedInstructionRef
    references: tuple[EvidenceSelector, ...]
    aliases: tuple[ResourceRequirement, ...]
    tools: frozenset[OperationKind]
    rules: DeterministicRuleSet
    model_profile: ModelProfileRef | None
    limits: Limits
    memory: MemoryPolicy                # default durable_write=False
    ports: tuple[WorkflowPort, ...]
    test_fixtures: FixtureSetRef
    content_hash: Digest
    owner: OwnerRef
    # Reviewer/signature/lifecycle stored as governed publication metadata.

@dataclass(frozen=True)
class PlanPins:
    node_versions: tuple[NodeVersionHash, ...]
    workflow_version: WorkflowVersionHash | None
    binding_revisions: tuple[BindingRevisionHash, ...]
    schema_hashes: tuple[Digest, ...]
    mapping_hashes: tuple[Digest, ...]
    model_config: ModelConfigHash
    initial_policy_revision: PolicyRevision
    source_snapshots: tuple[SourceSnapshotRef, ...]

@dataclass(frozen=True)
class CompiledPlan:
    format_version: PlanFormatVersion
    pins: PlanPins
    instructions: tuple[InstructionSectionRef, ...]
    steps: tuple[Step, ...]
    edges: tuple[TypedProjection, ...]
    limits: EffectiveCeilings
    result_schema: SchemaRef
    hash: Digest
    # Immutable artifact. No credential, conversation ID, mutable scratch or grant.

Step = Search | SourceRead | StructuredQuery | CodeNavigate | MemoryRead \
     | ScopedMemoryWrite | ModelReason | VerifyEvidence | ValidateOutput \
     | Conditional | ApprovalBarrier | EmitResult
# These are closed typed variants, not arbitrary Python or shell code.
# A bounded reason step can propose further typed operations within its ceiling.
# Top-level workflow is a validated DAG; nested reasoning depth is separately bounded.

@dataclass(frozen=True)
class EphemeralEnvelope:
    mandatory_policy: tuple[InstructionSection, ...]
    reviewed_node_instructions: tuple[InstructionSection, ...]
    task: UntrustedTaskData
    evidence: tuple[AuthorizedEvidenceView, ...]
    mapped_inputs: ValidatedUntrustedFields
    # Built per node attempt. No global context pointer or predecessor transcript.

@dataclass(frozen=True)
class Evidence:
    id: EvidenceId
    source: SourceId
    source_version: SourceRevision
    locator: SpanLocator
    content_hash: Digest
    method: ExtractionMethod
    retrieved_at: UtcTimestamp
    access: EvidenceScopeDescriptor
    classification: Classification
    calculation: CalculationProvenance | None  # query, parameters, snapshot, result hash
    temporal: TemporalProvenance | None        # valid interval, recorded time, supersedes

class RunOutcome:
    run_id: RunId
    status: RunStatus
    result: ValidatedResult | None
    evidence: tuple[AuthorizedEvidenceView, ...]
    claims: tuple[ClaimEvidenceLink, ...]
    pins: PlanPins
    warnings: tuple[Warning, ...]
    missing_data: tuple[MissingInput, ...]
    usage: Usage
    trace_id: TraceId
    # Domain error/status taxonomy maps to existing core statuses at generic endpoints.

class Client:
    async def run(self, intent: Invocation) -> RunOutcome:
        raise NotImplementedError
    async def submit(self, intent: Invocation, *, idempotency_key: str) -> RunTicket:
        raise NotImplementedError
    async def status(self, run_id: RunId) -> RunSnapshot:
        raise NotImplementedError
    async def cancel(self, run_id: RunId, *, expected_revision: int) -> RunSnapshot:
        raise NotImplementedError

class Execution:
    async def accept(self, actor: AuthenticatedActor, intent: Invocation,
                     idempotency: IdempotencyKey) -> RunTicket:
        raise NotImplementedError  # atomically pin/validate plan and create run
    async def advance(self, lease: FencedRunLease) -> RunTransition:
        raise NotImplementedError  # reload current authority; drive ready steps

class ScopedBroker:
    async def perform(self, operation: TypedOperation,
                      capability: PrivateRunCapability) -> OperationOutcome:
        raise NotImplementedError  # authorize, reserve, dispatch, verify, settle

class ExecutionAdapter(Protocol):
    async def execute(self, step: AuthorizedStep, runtime: ScopedRuntimePort) -> StepOutcome:
        raise NotImplementedError
    # runtime exposes only scoped operations, bounded model calls and checkpoints.
    # Adapter itself receives no unscoped backend handles or provider credentials.

class Authority:
    async def authorize(self, capability: PrivateRunCapability,
                        action: ResourceAction) -> FreshPermit:
        raise NotImplementedError
    # FreshPermit is internal, action/resource/epoch-bound and not caller-constructible.

class BudgetLedger:
    async def reserve(self, capability: PrivateRunCapability,
                      attempt: AttemptId, ceiling: UsageReservation) -> Reservation:
        raise NotImplementedError
    async def settle(self, reservation: Reservation, usage: ObservedUsage) -> None:
        raise NotImplementedError

class ResourceConnector(Protocol):
    async def validate(self, config: SafeConnectorConfig, scope: ConnectorScope) -> ValidationReport: ...
    async def discover(self, config: SafeConnectorConfig, scope: ConnectorScope) -> ResourceSchema: ...
    async def preview(self, config: SafeConnectorConfig, scope: ConnectorScope, limit: int) -> Preview: ...
    async def read(self, request: ResourceRead, scope: ConnectorScope) -> EvidenceBatch: ...
    async def changes(self, cursor: OpaqueCursor | None, scope: ConnectorScope) -> ChangeBatch: ...
    async def health(self, scope: ConnectorScope) -> HealthReport: ...
    # Capability flags reject unsupported operations; scoped worker resolves secrets.

class NodeRegistry:
    async def publish(self, actor: AuthenticatedActor, proposal: Publication,
                      idempotency: IdempotencyKey) -> PublicationReceipt: ...
    async def resolve(self, actor: AuthenticatedActor, selector: NodeSelector) -> PublishedNode: ...
    async def rollback(self, actor: AuthenticatedActor, target: PublishedNodeRef,
                       expected_revision: int, idempotency: IdempotencyKey) -> PublicationReceipt: ...
    # Draft validation/testing/review/catalog are governed registry operations too.

class Memory:
    async def read(self, query: ScopedMemoryQuery, capability: PrivateRunCapability) -> tuple[Evidence, ...]: ...
    async def write(self, item: ValidatedMemoryItem, capability: PrivateRunCapability) -> MemoryReceipt: ...
    # No global-write method; scope derived from capability, never raw caller keys.
```

## Module ownership and deployment

| Module | Owns | Does not own |
|---|---|---|
| `contracts` | Domain types, input/result schemas, normalized records, evidence and operation union | Framework objects, storage schema, policy decisions |
| `resources` | Canonical source registry, connector contracts/capabilities, mappings, lifecycle, discovery/preview, sync checkpoints, drift quarantine and health | A second source identity, node publication, model authority |
| `nodes` | Immutable manifests, schemas, package validation, reviewed instruction bundles, bindings, lifecycle, publication/rollback, authorized catalog, memory namespace rules | Execution workers, global prompt changes, source grants |
| `execution` | Compile query/node/workflow plans, deterministic routing, DAG validation and projections, run state machine, budget ledger, cancellation and bounded retries | Connector-specific APIs, secrets, independent permission logic |
| `policy` | Identity-derived scope intersection, current ACL/epoch checks, role separation, provider and classification policy, private capabilities | Content inference, granting rights from a node manifest |
| `evidence` | Canonical evidence identity/provenance, claim linkage, citation validation, freshness/conflicts and disclosure checks | Truth guarantees from entailment scores |
| `memory` | Scoped durable memory, temporal intervals/supersession, approved sharing policy, retention, exportable facts | Default writes, global promotion or implicit workflow inheritance |
| `governance` | Approval requests, human decisions, proposal hash/revision binding, expiry, decision audit | Model execution or production action dispatch |
| `adapters` | Native/platform execution, retrieval, model gateway, optional graph, connectors, secret storage implementations | Public vendor types or self-authorized operations |
| `storage` | PostgreSQL repositories, transaction fences, RLS, jobs/outbox, tenant-scoped blobs, migrations/export | Alternate business policy |
| `api`, `mcp`, `sdk`, `cli`, `ui` | Transport validation, identity/session establishment, protocol mapping, thin management UI | Parallel orchestration logic |

One Python modular monolith package. Deploy API/MCP, ingestion worker and separately isolated execution worker from the same versioned release, PostgreSQL plus optional pgvector and tenant-scoped local content-addressed storage. Native simple execution need not enter an untrusted-code sandbox; recursive execution does. No mandatory Redis, Kafka, distributed graph, workflow SaaS or Kubernetes. Optional adopted platform is a replaceable service adapter and must justify incremental operational cost in bake-off. Thin management UI can be served with the API; it neither owns policy nor changes the no-UI core deployment option.

## Dominant access patterns and persistence

**Generic query:** authenticated intent -> compile generic plan without reading node instruction catalog -> scoped operation dispatch -> validated evidence/result. Stable core-policy and generic-envelope hashes must match before/after unrelated node publication, with deterministic route/evidence fixtures. No singleton mutable conversation or selected-node variable.

**Node invocation:** resolve published alias/version and tenant binding in one consistent transaction; pin package and mapping hashes, model profile and available source snapshots. Read required grants, verify schema/compatibility and reject missing bindings. Compile independently into a private envelope. A node's declared tools restrict authority; they never create it. Resolve the same canonical source used by other nodes without duplicate sync state.

**Workflow:** workflow version contains exact node versions and typed edge projection hashes. Planner rejects cycles, incompatible schemas, unknown field paths, missing required inputs and prohibited data-classification crossings. Interpreter starts independent ready branches with separate scratch and memory namespaces; only explicitly mapped validated fields and reauthorized evidence IDs cross edges. Conditions are a small bounded expression AST over validated fields, not arbitrary evaluation. Missing mandatory data halts dependents while independent branches may finish and produce a clearly partial run.

**Publication/rollback:** unique `(tenant_id, node_id, semver)` version rows hold immutable content hash; lifecycle and signatures are audited metadata, not payload edits. Active pointer update, expected revision check and audit event commit atomically. Tests bind to exact content hash, binding/test policy revision and fixture set so a stale successful test cannot authorize edited content. Rollback updates active pointer for new runs only; existing plans preserve pins subject to current revocation. Retired/disabled node versions fail the next operation check. Manifest import limits package size, rejects unsafe YAML constructs/path escapes, remote schema fetching, executable directives and unreviewed references.

**Resource sync:** canonical `sources` identity with `resource_configs`, mapping versions, credentials references and separate lifecycle/health. Source validation/discovery/preview/sync are leased jobs. At-least-once updates keyed by `(tenant, source, native_id, source_revision)`; publish normalized data/snapshot, processing outcome and durable checkpoint atomically. A breaking field type enters quarantine and prevents a cursor silently acknowledging unprocessed critical records. Resume may process quarantined batches after a reviewed mapping revision. Tombstones and ACL revisions take effect before async derived-view cleanup. Retire prevents reads immediately; physical deletion follows configured retention. Live-only source cannot acquire indexing through node publication.

**Storage shape:** extend all core and companion PRD tables; add `compiled_plans`, `budget_accounts`, `budget_reservations`, `run_step_attempts`, `outbox` and `revocation_epochs` only where selected platform does not provide equivalent semantics. All tenant-owned records use tenant-inclusive primary/unique keys and foreign keys. Store plan by `(tenant, plan_hash)`, runs by `(tenant, run_id)`, node version by `(tenant, node_id, version)`, edges by `(tenant, workflow_version, edge_id)`, memory by `(tenant, node, sharing_domain, namespace, compatibility, item_id)`. Index ready jobs on `(state, available_at)` with leased-owner/fence, catalog on tenant/lifecycle/authorized owner and typed ports, source evidence on `(tenant, source, version)`, temporal facts on scope plus validity interval. Tenant is set transaction-locally from authenticated identity; non-owner service roles cannot bypass RLS. Compound joins always include tenant. Blob paths include tenant and content hash; graph IDs map to canonical scoped facts and graph is disposable.

**Evidence/caches:** canonical evidence registry reauthorizes resolution/display, graph traversal, cached result read and workflow handoff. Structured claims retain supporting source dependencies even after summarization. For derived output without fine-grained provenance, conservatively label the entire result with the union of contributing source dependencies; revocation withholds it rather than leaking transformed content. Cache keys include tenant/principal/sharing domain, current policy revision, source versions, plan/node/binding/schema/model hashes, query and relevant workflow inputs. Cache hit still performs current permission/tombstone checks. Graph/query ranking must filter ACLs before ranking, including counts and relationship expansion; never fetch broad top-k and filter after scoring.

## Isolation, revocation and budget invariants

1. Effective authorization is `principal ∩ tenant policy ∩ current resource ACL ∩ node grants ∩ workflow grants ∩ runtime restrictions`; generic execution omits node/workflow dimensions without gaining implicit source rights. One denied term denies dispatch. Configuration pins are not authority pins.
2. The compiler orders platform security, tenant policy, reviewed node instructions, then task instructions. Same-level contradictions fail validation or require review; authority is enforced by code, never prompt order. Untrusted documents/events/MCP results/precedessor fields stay separately serialized data. Security and mandatory policy text cannot be truncated; overfull mandatory context rejects compilation. Evidence truncation retains locator/provenance and explicit warning.
3. Every operation, provider dispatch, source/backend read, memory/cache read, edge handoff and external result display checks current authorization and data policy. Resource ACL freshness cannot be established -> deny/unavailable, never stale permissive fallback. A backend that cannot enforce scoped filtering is disqualified or restricted to physically partitioned authorized datasets with proved isolation; post-filtering does not satisfy FR-04.
4. Revocation transaction advances policy/resource epoch and tombstone/disabled state before enqueueing cleanup. Authorization and dispatch admission have an explicit ordering against that transaction; dispatch carries epoch and adapter checks it again when opening access. A read admitted before revocation may finish, but evidence/result delivery rechecks and removes revoked dependencies. Already transmitted content cannot be recalled. Repeated polling/stream chunks are separately gated. Leases and async invalidation alone do not grant revocation correctness.
5. Node scratch is keyed by tenant/run/node-attempt and expires. Durable memory is off by default; explicit opt-in requires validated typed data, evidence, compatible version range, authorized principal or reviewed sharing policy and retention. No model operation can write global policy/context. Provider conversation IDs are isolated by tenant/run/node attempt and never reused across isolation domains. A deliberate memory migration is a governed operation, not automatic version fallback.
6. Models only receive a restricted tool channel; sandbox has no provider credentials, host mounts, network, shell or unscoped storage. All recursive tool/model calls go through the same ledger and scope. Third-party connectors run with constrained process identity, specific credentials, egress allowlists and bounded output; trusted operator installation only. DNS/IP/redirect checks, explicit local path roots and symlink-safe opens are connector boundary requirements, not planner suggestions.
7. One budget root belongs to each request/workflow; children inherit ceilings and cannot replace it. Transactionally lock ancestor accounts in canonical order, verify `used + reserved + requested <= cap` at every ancestor, insert unique `(run, operation_attempt)` reservation and increment counters atomically. Parallel workers cannot independently spend the same remaining allowance. Child limits are additional caps, not duplicated root allocations. Depth checked on entry; deadlines enforced externally and cancellation propagates.
8. Reserve tool/model counts, bounded input/output tokens and conservative integer monetary ceilings before dispatch. Deterministic prompt/token sizing and maximum output bound precede provider call. Unknown paid model price denies cost-capped execution absent conservative operator rate. Settle once by reservation ID; ambiguous/lost responses retain reservation or conservatively charge it until reconciled. Retrying an idempotent operation reuses outcome; a new provider attempt requires a new reservation. Provider billing can exceed estimates in flight; report this limitation and cancel further work, rather than promise an absolute billing cap.

Default ceilings follow core §7: 30 tools, 12 model calls including descendants, depth 2, 60 seconds, 64k input/8k output tokens total, USD 0.50 estimated paid ceiling. Recursion starts disabled. A workflow budget spanning human wait needs an explicit policy: proposal is to suspend active-execution timer during durable wait, retain absolute workflow expiry separately, and never reset cumulative token/call/cost budgets. This requires a documented ADR because core wall-clock wording alone does not define approval waits.

## Approval, failure and recovery semantics

Approval is a durable barrier containing exact proposal/evidence/config hashes, required role, source policy revisions, expiry and decision revision. A model produces a proposal type; only authenticated governance endpoint can create a human decision type. Check separation of duties and reject self-approval for sensitive exception/policy flows. Commit decision, audit and resume job together; no worker remains reserved during human wait. Resume rechecks actor/approver authority, latest policy, node disable state, evidence freshness, expiry and proposal hash. Stale approval cannot authorize refreshed or changed findings; require reevaluation and new approval as needed. Exception expiry cannot renew automatically. Recommendations and approvals still do not perform source or production side effects.

Runs and attempts use compare-and-swap revisions plus fencing tokens so an expired worker cannot publish after replacement. Checkpoint only validated typed outputs and evidence references, never private prompt transcripts. Commit step outcome, idempotency record and runnable child jobs atomically. Crash before commit permits safe retry; crash after commit reuses durable outcome. A timed-out external call with unknown outcome is marked ambiguous, with its budget reservation retained; safe read retries follow bounded exponential backoff/jitter and deadline, not blind replay of model calls. No exactly-once network promise.

Outcome states distinguish `complete`, `partial`, `insufficient_evidence`, `denied`, `budget_exhausted`, `unavailable`, `stale`, `invalid_output`, `awaiting_approval`, `cancelled`. Existing generic core status values remain compatible; richer node/workflow states are explicitly versioned schemas. Invalid output cannot cross workflow edges. A bounded output-repair attempt consumes the same root budget. Typed result validation does not prove correctness; verify evidence existence/version/span/authorization deterministically, entailment separately and with stated uncertainty. Missing telemetry produces inconclusive adjudication, never fabricated disposition. Operational failures may fall back only to already authorized equivalent operations/providers; route and reason are recorded. No global node fallback, unrestricted source fallback or hidden external transfer.

Cancellation updates durable run state/fence and propagates to adapters/sandbox. Termination is best effort for in-flight provider billing, but late output cannot publish into a cancelled run. Resource jobs have retry counts, deadline, sanitized diagnostics and dead-letter states. Pausing sync does not erase cursor; credential reauthentication rotates reference without resetting ingestion history. Secrets are resolved only in broker/connector/model workers, encrypted at rest with external key and excluded from logs/backups/config export. Backup recovery includes referenced metadata/blobs, secrets recovery procedure and revocation restoration; RPO 24h/RTO 4h are targets requiring a drill.

## Interface and adoption boundaries

REST preserves core `/v1/query`, `/search`, `/sources`, `/evidence/{id}`, `/runs/{id}`, health and readiness. Resource, node, workflow and approval paths extend those exact source identities as companion §8 specifies. Mutations require roles, idempotency keys and optimistic revisions; jobs return IDs with sanitized poll/SSE status. MCP core query/search/read/sql/symbol/history and companion node list/describe/run/workflow/status tools invoke the same domain operations. Administration/approval are absent as model tools by default. Local stdio remains read-only; remote Streamable HTTP authenticates identity. SDK and CLI mirror domain semantics, named `raggard` rather than ACE; UI is a thin management client and never sees saved secrets. Protocol capabilities may differ deliberately (human admin actions absent from default MCP), but overlapping operations share one contract and behavior.

Build/adopt ownership is provisional: Raggard owns externally stable contracts, policy/evidence acceptance, plan semantics, scope, isolation tests, evaluation and integration. Adopt tested parsing, retrieval, recursive inference, SQL, graph, protocol, UI and durable runtime mechanisms where they pass contract tests. Evaluate RAGFlow, TrustGraph and thin PostgreSQL/DSPy under identical snapshots, permissions, models and aggregate budgets. Score quality 30%, evidence/ACL 25%, operations 15%, portability 15%, latency/cost 15%; mandatory gates are zero known ACL bypasses, stable version citations, read-only broker, exportable metadata and license acceptance. RAGFlow >=80 plus all gates requires ingestion/retrieval reuse; if full routing/recursion/memory/evidence requirements also pass, adopt wholesale, allowing the platform to implement plan execution. Do not implement duplicate services to preserve this candidate's diagram. If adapter hooks cannot preserve live revocation or shared reservations, the capability fails the gate rather than being approximated in a wrapper.

DSPy is proposed for recursive mode behind `ExecutionAdapter`; no imported upstream API is assumed. Native PostgreSQL FTS plus pgvector are a candidate retrieval backend, not BM25. Evaluate real BM25 if recall fails. DuckDB is restricted to approved snapshots. Graphiti and its backend are optional and separately license-reviewed; temporal facts remain canonical/exportable. Docling P0 PDF requirement from companion requires a verified supported parser even though core calls it optional. Haystack, LlamaIndex, LightRAG, LangGraph, dlt, Airbyte, Singer/Meltano and OPA are alternatives or narrowly scoped optional adapters, not simultaneous default dependencies. New dependencies need exact release/commit/license and transitive review, 90/180-day maintenance evidence, CVE/SBOM checks, tested Python/wheel compatibility, lock hashes, migration/export cost and quarterly replacement triggers. No dependency research was executed by this runner; the parent's research artifact owns that evidence.

## Contradictions and proposed resolutions

| Tension | Proposed documented resolution; requirements remain unedited |
|---|---|
| ACE names in both PRDs vs Raggard mission | New package/CLI/docs use Raggard. Record legacy ACE as prior name; decide manifest `ace/v1alpha1` compatibility explicitly through a versioned import alias, without silently rewriting source requirements. |
| Core no UI vs companion management UI P0 | Core distribution remains headless; combined product includes thin optional management frontend as companion P0 acceptance scope. |
| Core optional PDF parsing vs companion PDF P0 | Combined product must support PDF; adopt tested parser adapter. DOCX remains optional unless separately required. |
| Core FR-12 temporal P1 vs companion scoped memory P0 | Implement scoped namespace, retention and no-write-default safeguards at P0. Full bitemporal historical query/Graphiti remains P1; disabled history tools are advertised honestly. Templates needing historical inputs must label missing evidence, not pretend P1 exists. |
| Core export P1 vs companion JSONL/package export P0 and mandatory platform export gate | P0 includes config/package/normalized metadata export and backup recovery required for portability; full graph/Parquet and historical export remain P1. Precise export matrix needs ADR acceptance. |
| Hard monetary cap vs provider usage can exceed estimates | Hard admission/reservation policy with conservative bounds; actual remote billing bounded only to provider guarantees. Publish observed/estimated usage separately. |
| Immutable pins vs latest ACL/revocation | Pin configuration and evidence versions for audit; authorize against current grants on each access and result disclosure. Replay cannot revive revoked rights. |
| 60s wall clock vs durable human wait | Distinguish active execution deadline and absolute approval/workflow expiry without resetting cumulative spend. ADR needed before implementation. |
| Adopt wholesale if qualifying vs owning router/policy/evidence | Own contracts and enforced invariants; delegate internal mechanisms to verified platform adapter. Wholesale adoption must not mean bypassing broker or duplicating orchestration. |
| Proposed implementation-ready wording vs mandatory Phase 0 gates | Documentation is ready for evaluation only; production work remains gated by architecture approval, required bake-off, licenses and compatibility evidence. |

## Priorities and requirement coverage

| Priority / slice | Requirement references | Design/acceptance anchor |
|---|---|---|
| P0 discovery and gates | Core §§5, 11–15; companion §§10–14; FR-15, GOV-02 | Executed platform comparison, dependency checks, ADRs, threat model, reproducible fixtures; no superiority claim from sketches |
| P0 identity/storage/contracts | Core §§4,8–10; FR-08/09/10; SCN-03/04/05, GOV-01 | RLS/non-owner roles, composite tenant FKs, canonical evidence, root ledger, current authorization and transport parity |
| P0 sources/onboarding | FR-01/02/03/06; RIH-01–06 | Six families: files, Git, HTTP/OpenAPI, PostgreSQL, S3-compatible, approved MCP; formats Markdown/text/code/CSV/JSON/JSONL/PDF; wizard, scoped previews, mapping, health, scheduling, reauth and tombstones |
| P0 retrieval/query | FR-04/05/07/08 | ACL-before-ranking lexical/vector/exact RRF, deterministic routes/reasons, commit/line code evidence, reproducible SQL/snapshot analytics, safe fallback |
| P0 declarative specialization | SCN-01–07 | Immutable registry/package schemas, author/test/review/publish/rollback, ephemeral compiler, explicit bindings, versioned run provenance, authorized catalog, scoped memory default off |
| P0 composition and approvals | WF-01–04 | Typed DAG, deterministic conditions, explicit projections, atomic child budgets, fenced checkpoints, cancellation, human decision expiry and reauthorization |
| P0 recursive capability with release flag | FR-11, FR-10, GOV-02 | DSPy adapter only if sandbox, inherited scope/budget and complex evaluation pass; stays disabled otherwise |
| P0 delivery/operations | Core §§10–13; companion §§11–13 | Compose, migrations, seed demo, UI smoke/CLI/API parity, metrics/redacted trace, backups/restore, retention, docs/runbook and acceptance metrics |
| P1 optional features | FR-12/13/14/16, RIH-07, SCN-08 | Temporal as-of/conflicts, context cache, reranking/allowed provider fallback, full graph/Parquet export, streams/webhooks, automatic node selection/canary, bounded loops/schedules only after safety tests |
| P2 connector expansion | Companion §4.1 | Extra SaaS, OCSF/ECS, other SQL/graph endpoints; no unsupported catalog claims |

Five templates are data packages with distinct typed results: threat observations/hypotheses and missing data; adjudication proposal vs reviewer disposition/outcome; recommendations with impact/effort/prerequisites and no execution; exceptions with owner/policy/scope/compensating controls/start/expiry and separate decision; reporting deterministic counts, authorized final decisions and explicitly labeled pending items. Every schema carries version, node/hash, status, evidence IDs, warnings, missing data, confidence semantics and trace. Evaluate each on >=50 labeled cases; adjudication macro-F1 >=0.85 target is not certification. Specialized improvement >=10 percentage points or keep experimental; reporting counts must match fixtures exactly.

Core reference evaluation remains at least 200 labeled held-out/tuning-separated queries on 100k spans and 10 simple concurrent requests, with 1M-scale separately; 8 vCPU/32 GiB/SSD. Preserve core recall >=85%, answer accuracy >=80%, simple regression <=5pp, complex improvement >=10pp or experimental, locator >=99%, human claim support >=95%, zero unauthorized disclosure in tested cases, simple retrieval p95 <=2s and answer <=10s, complex <=60s or partial. Preserve companion setup median <=5min and 90%/20 tasks without code, publication <=5s, compile p95 <=200ms and catalog <=500ms, >=1,000 isolation cases with zero unauthorized dispatches, >=99% typed validity after bounded retry and local freshness <=60s p95. All are unmeasured release gates. Trace every numbered requirement and prose/security obligation to concrete tests before release.

## Verification and grounding evidence

Executed read-only inspection commands (successful except the explicitly noted empty source inventory):

```text
cat AGENTS.md
wc -l PRD.md docs/requirements/resource-integration/PRD.md
sed -n '1,160p' PRD.md
sed -n '161,340p' PRD.md
sed -n '1,165p' docs/requirements/resource-integration/PRD.md
sed -n '166,325p' docs/requirements/resource-integration/PRD.md
cat README.md tasks/STATUS.md docs/DEVELOPMENT_TOOLCHAIN.md
rg --files -g '!**/.git/**' -g '!**/node_modules/**' -g '!**/.venv/**'
```

Both PRDs fully inspected: core 294 lines, sections 1–15; companion 325 lines, sections 1–14. Initial combined output was truncated, so full non-truncated chunk reads above replaced it. Targeted `rg --files` for ARCHITECTURE/DEVELOPMENT_PLAN/DEFINITION_OF_DONE/SECURITY/backlog/dependencies/RTM/contracts/ADR/src returned no matches at inspection time (exit 1); this is greenfield grounding, not proof that another parent agent cannot create them concurrently. Read architect SKILL.md, runner-prompt.md, rationale-template.md and design-red-flags.md in full. Red-flag self-screen: compiler/interpreter grouped by ownership, no pass-through service stack, no transport/vendor types in domain, no shared mutable prompt; platform adapters exist only for real policy/protocol conversion.

Section inspection checklist: core executive/problem/personas/architecture and deployment/OSS and mandatory bake-off/FR table/routing/data contracts/interfaces/security/evaluation/backlog/acceptance/open decisions/research-reference caveats; companion purpose/personas/architecture/connectors and wizard and SDK and ingestion/node manifest and compiler and discovery/workflows and templates/FR table/API/security/OSS/evaluation/acceptance/sequence/open decisions. No referenced external page was used to assert current facts; upstream validation remains another Phase 0 task.

Planned runtime verification, **not executed**: unit compilation and schema tests; contract tests for each connector/execution adapter and transport parity; PostgreSQL integration for RLS/composite FKs/revocation/budget races/rollback fencing; adversarial injection/path/SSRF/sandbox/cache/graph tests; E2E onboarding/publish/workflow/approval/rollback; crash and backup recovery drills; evaluation CLI with fixed snapshots/model/permissions/budgets. No application, dependency install, runtime trial, benchmark or passing product test is claimed by this document. Recommended next task is parent synthesis and independent review, then resolve Phase 0 gates before production implementation.
