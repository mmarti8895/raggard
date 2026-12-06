# RG-P0-A: Deep domain services with an authoritative broker

Status: design candidate, 2026-12-04. No implementation, dependency installation, upstream verification, or benchmark is claimed. Repository inputs are unchanged. Product spelling is Raggard; quoted requirement references retain their source identifiers.

Task contract: dependencies are `AGENTS.md`, `PRD.md` and `docs/requirements/resource-integration/PRD.md` (RI PRD), read in full. Scope is a usage-first architecture candidate, contracts, alternatives, invariants, risk and verification design. Non-goals are production code, selecting an untested platform, modifying requirements, remote changes or deployments. Acceptance is a coherent design covering all PRD sections and requirements, including revocation, concurrency, approval and failure behavior. Completion evidence appears below. Architect phases: Ground complete against specification; Sketch complete; Agree and synthesis belong to parent arena; Implement and Scrap not entered because Phase 0 is design-only.

## Problem

Raggard must give agents useful, current, attributable context without granting agents ambient data access. Resource onboarding and independent domain nodes add administrative state and concurrency without permission to mutate the generic engine. The proposed shape makes the policy/broker the only execution authority, gives each domain service ownership of a durable invariant, and treats models, connectors, retrieval engines and optional graph services as replaceable adapters. A thin persisted DAG coordinates already-authorized capabilities; it is not a general agent framework. Source systems remain authoritative. The custom-core shape is a candidate, conditional on the mandatory platform bake-off; a winning whole platform can implement the same external contracts if it preserves every invariant.

## Usage (caller's view)

These are proposed Raggard API signatures, not claims about upstream APIs. Authentication is established by the transport/client configuration; request bodies contain no tenant or principal override.

```python
from raggard import Client, Query, SourceSelection, Limits, NodeInvocation

# Generic queries never enumerate, select or compile specialized nodes.
client = Client(connection=authenticated_connection)
result = await client.query(Query(
    text="Where is token redaction implemented?",
    sources=SourceSelection.only([repo_source_id]),
    limits=Limits(tool_calls=10, timeout_ms=15_000),
))
for evidence in result.evidence:
    print(evidence.locator, evidence.version, evidence.content_hash)

# A selected, immutable node version adds context only for this invocation.
analysis = await client.nodes.run(NodeInvocation(
    node="security.threat-analysis", version="1.2.0",
    input={"event_id": "synthetic-event-1"},
    limits=Limits(tool_calls=8),
))
assert analysis.node.version == "1.2.0"
# Result may explicitly be partial, insufficient_evidence, denied, etc.
```

```python
# Resource administrator: deliberate preview/approval stages are user journeys,
# not internal pipeline methods that every query caller must coordinate.
source = await client.resources.create(
    connector="postgres", config=approved_view_config,
    credential=credential_reference, idempotency_key="setup-42",
)
job = await client.resources.validate(source.id, expected_revision=source.revision)
report = await client.jobs.wait(job.id)
preview = await client.resources.preview(source.id, limit=20)
mapped = await client.resources.map(source.id, mapping=mapping_spec,
                                    expected_revision=report.resource_revision)
await client.resources.publish(source.id, expected_revision=mapped.revision,
                               idempotency_key="publish-42")
# Authorized binding operations reuse this source registration and sync cursor.
```

```python
# Analyst submits a versioned DAG; the client is not its scheduler.
run = await client.workflows.run(
    workflow="security.triage", version="1.0.0",
    input={"event_id": "synthetic-event-1"}, idempotency_key="triage-42",
)
pending = await client.runs.get(run.id)
# A distinct authenticated human session, never a model tool, decides.
decision = await human_client.approvals.decide(
    pending.approval.id,
    decision="approve", expected_revision=pending.approval.revision,
    proposal_hash=pending.approval.proposal_hash,
    reason="Reviewed synthetic case", idempotency_key="review-42",
)
# Approval authorizes the recorded decision only, not an external source mutation.
```

## Shape

### Modules and ownership

Use a Python modular monolith with isolated worker processes. Public boundaries are domain types; HTTP/MCP/Pydantic/storage objects are translated at adapters, per boundary-discipline. Do not create repository/service/use-case wrappers for each table. A domain service hides the multi-record transition it owns, per interface-depth. The normal call chain is transport → owning service → broker/backend; persistence helpers are private to their owning module.

| Owner | Knowledge and transactions owned | Public operation surface | May depend on |
|---|---|---|---|
| `security` | Identity mapping, policy evaluation, grant intersection, revision checks, resource/principal denial state | `authorize`, `recheck`, authorized catalog projection | Domain types; private policy persistence |
| `execution` | Broker dispatch, shared budgets, provider policy, cancellation, attempt lifecycle | `open_run`, `invoke`, `cancel`, `reserve/settle` internally | Security, evidence; adapter ports |
| `resources` | One source registry, mappings, connector manifests, lifecycle, sync checkpoints and publication, credential references | `create/validate/discover/preview/map/publish`, `sync`, lifecycle controls, health | Security; constrained connector worker port; evidence publication |
| `context_nodes` | Immutable node packages, bindings, publication pointers, compatibility and ephemeral compilation | `validate/test/publish/rollback`, `describe/list`, `run` | Security, execution, evidence; scoped memory port |
| `workflows` | Versioned DAGs, mappings, step state, persisted checkpoints and human approval requests/decisions | `validate/publish/run/status/cancel`, `decide` | Nodes, security, execution/evidence |
| `knowledge` | Derived lexical/vector/code/temporal views and authoritative normalized source versions | `search`, `symbols`, `history`, snapshot lookup | Security, evidence; retrieval/graph adapters |
| `evidence` | Canonical source/version/span references, claim links, provenance, freshness and output validation | `verify`, `read_authorized`, `validate_result`, export projection | Security; source-version storage |
| `api`, `mcp`, `sdk`, `cli`, `ui` | Transport authentication and schema translation, status rendering | Versioned external interfaces | Owning services, no direct DB/connectors |
| `adapters` | Vendor SDK types and protocol quirks; secrets only in allowed worker/gateway | Private implementations of ports | Domain contracts, upstream libraries |
| `evaluation` | Corpus/labels, identical-budget baselines, evaluation manifests and release reports | CLI `raggard eval` | Public interfaces and fixtures, no privileged bypass |

The security evaluator owns authorization semantics. Backend checks repeat enforcement using that same decision model, not independent policy implementations. Execution composes policy, budget and dispatch; it does not own resource lifecycle or node publication. Evidence owns normalization and verification instead of teaching every transport how citations work. Temporal facts and scoped node memory are distinct: facts describe source knowledge; memory is explicit, permissioned retained context. A single shared evidence contract joins both.

### Core structures

```python
# Immutable domain records; constructors validate invariants. Serialized schemas
# are generated/validated separately. Opaque handles are not caller-mintable.
TenantId; PrincipalId; SourceId; NodeId; RunId; EvidenceId; Revision; ContentHash

@frozen
class AuthenticatedActor:
    tenant: TenantId
    principal: PrincipalId
    authentication_epoch: Revision

@frozen
class Authority:
    # Upper bound minted by security, not proof that access remains current.
    actor: AuthenticatedActor
    source_operations: FrozenMap[SourceId, FrozenSet[Operation]]
    classifications: FrozenSet[Classification]
    policy_revision: Revision
    node_grant_revision: Revision | None
    workflow_grant_revision: Revision | None

@frozen
class ExecutionScope:
    run: RunId
    authority: Authority
    node: PinnedNode | None
    parent_budget: BudgetAccountId
    child_limits: Limits
    scratch_namespace: ScratchNamespace
    deadline: Timestamp

@frozen
class SourceVersion:
    tenant: TenantId
    source: SourceId
    native_object_id: str
    immutable_revision: str
    content_hash: ContentHash
    mapping_revision: Revision
    classification: Classification
    acl_reference: AclReference
    published_at: Timestamp

@frozen
class Evidence:
    id: EvidenceId
    source_version: SourceVersionRef
    locator: FileLines | DocumentPages | RecordLocator | QuerySnapshot
    content_hash: ContentHash
    extraction_method: ExtractionMethod
    retrieved_at: Timestamp
    access_scope: AccessDescriptor  # no secret grant or source enumeration leak
    validity: ValidityInterval | None
    recorded_at: Timestamp | None
    freshness: Freshness
    lineage: tuple[EvidenceId, ...]

@frozen
class Calculation:
    normalized_query: ReadOnlyQuery
    parameters: RedactedParameters
    snapshot_ids: tuple[SourceVersionRef, ...]
    result_hash: ContentHash

@frozen
class PinnedNode:
    id: NodeId
    version: SemVer
    package_hash: ContentHash
    binding_revision: Revision
    input_schema_hash: ContentHash
    output_schema_hash: ContentHash
    model_configuration_hash: ContentHash

@frozen
class ContextEnvelope:
    mandatory_policy: PolicyInstructions
    reviewed_node_instructions: ReviewedInstructions | None
    task: TaskData
    evidence: tuple[UntrustedEvidenceContent, ...]
    mapped_predecessor_data: ValidatedData | None
    memory: tuple[AuthorizedMemoryItem, ...]
    section_allocations: ContextAllocation
    configuration_hash: ContentHash

@frozen
class GroundedResult:
    run: RunId
    status: Complete | Partial | InsufficientEvidence | Denied | BudgetExhausted | Unavailable
    route: RouteDecision
    answer: str | None
    evidence: tuple[Evidence, ...]
    claims: tuple[ClaimWithEvidenceLinks, ...]
    warnings: tuple[Warning, ...]
    usage: Usage

@frozen
class NodeResult:
    core: GroundedResult
    node: PinnedNode
    policy_revision: Revision
    result: ValidatedTypedResult | None
    failure: Stale | MissingEvidence | InvalidOutput | OperationalFailure | None
    missing_data: tuple[MissingInput, ...]

@frozen
class WorkflowState:
    run: RunId
    workflow_version: ImmutableWorkflowVersion
    state: Queued | Running | AwaitingApproval | Complete | Partial | Failed | Cancelled
    step_states: FrozenMap[StepId, StepCheckpoint]
    parent_budget: BudgetAccountId
```

The domain result statuses preserve the core public enum. Node/workflow wrappers carry finer-grained failure and lifecycle reasons without overloading `complete` or silently adding new core meanings. Typed schemas are necessary but do not establish trust: validation proves shape; authority and evidence checks separately prove permission and provenance. Entailment remains a measured probabilistic check.

### Signatures and boundary contracts

```python
class Policy:
    async def authorize(self, actor: AuthenticatedActor,
                        intent: AccessIntent) -> Authority: raise NotImplementedError
    async def recheck(self, authority: Authority,
                      operation: ScopedOperation) -> CurrentPermit: raise NotImplementedError
    # Intersection: caller ∩ tenant ∩ source ACL ∩ node ∩ workflow ∩ runtime.
    # Absent optional node/workflow = no added restriction, not no tenant policy.

class Broker:
    async def open_run(self, actor: AuthenticatedActor,
                       request: RunRequest) -> ExecutionScope: raise NotImplementedError
    async def invoke(self, scope: ExecutionScope,
                     operation: ToolOperation) -> AuthorizedToolResult: raise NotImplementedError
    async def cancel(self, actor: AuthenticatedActor, run: RunId) -> CancelReceipt: raise NotImplementedError
    # TODO: current policy → atomic reserve → worker dispatch → bounded output →
    # current authorization → evidence verification → settle usage; audit all paths.

class Connector:
    capabilities: ConnectorCapabilities
    async def validate(self, config: ConnectorConfig, scope: ConnectorScope) -> ValidationReport: ...
    async def discover(self, config: ConnectorConfig, scope: ConnectorScope) -> ResourceSchema: ...
    async def preview(self, config: ConnectorConfig, scope: ConnectorScope, limit: int) -> Preview: ...
    async def read(self, request: ReadRequest, scope: ConnectorScope) -> EvidenceBatch: ...
    async def changes(self, cursor: ConnectorCursor | None, scope: ConnectorScope) -> ChangeBatch: ...
    async def health(self, scope: ConnectorScope) -> HealthReport: ...
    # Only constrained broker/worker entrypoints obtain ConnectorScope and resolved
    # credentials. Config contains references, never credentials. Scope is renewed.

class Retriever:
    async def search(self, request: SearchRequest, scope: BackendScope) -> RankedEvidence: ...
class Reasoner:
    async def run(self, request: ReasoningRequest,
                  tools: ScopedBrokerClient, model: ScopedModelClient) -> ReasoningResult: ...
class ModelProvider:
    async def generate(self, request: ProviderRequest,
                       permit: ProviderPermit) -> ProviderResponse: ...
class TemporalStore:
    async def history(self, request: HistoryRequest, scope: BackendScope) -> EvidenceBatch: ...
class ScopedMemory:
    async def read(self, query: MemoryQuery, scope: ExecutionScope) -> AuthorizedMemory: ...
    async def append(self, entry: ValidatedMemoryEntry, scope: ExecutionScope) -> MemoryReceipt: ...

class Nodes:
    async def run(self, actor: AuthenticatedActor,
                  invocation: NodeInvocation) -> NodeResult: raise NotImplementedError
    async def compile(self, package: PublishedNode, bindings: PinnedBindings,
                      scope: ExecutionScope, input: ValidatedData) -> ContextEnvelope: raise NotImplementedError
    # compile is internal; callers cannot splice privileged instructions.

class Workflows:
    async def run(self, actor: AuthenticatedActor, request: WorkflowRequest,
                  key: IdempotencyKey) -> RunReceipt: raise NotImplementedError
    async def decide(self, human: AuthenticatedHuman, request: ApprovalDecision,
                     key: IdempotencyKey) -> DecisionReceipt: raise NotImplementedError
```

### Dominant access paths

1. Generic request: transport derives actor → execution resolves source restriction and router → broker dispatches deterministic search/SQL/code first, bounded tool loop or flagged RLM only as necessary → evidence validates citations and authorization → response. No context-node lookup occurs. Optional typed classifier can suggest a route but cannot grant authority.
2. Node invocation: nodes resolves exact immutable package and active binding revision transactionally → validates input and required sources → broker opens reduced scope → nodes builds a fresh envelope → same core execution → validates typed output and evidence → returns pinned result. Package contains declarative reviewed instructions, deterministic rules and schemas only; no executable uploaded plugins.
3. Workflow: validator rejects cycles/incompatible ports/missing bindings/classification violations → run pins DAG, node versions and mapping hashes → ready steps are leased → every step gets separate scratch/envelope and child limits under one shared account → only mapped fields and reauthorized evidence IDs cross edges → checkpoints persist accepted results. Step transcripts, private scratch and conversation IDs never cross edges.
4. Ingestion: source job leases registration/checkpoint revision → connector reports changes under fresh scope → worker stages immutable normalized rows and indexes → source publication and cursor update commit atomically → next reads resolve committed snapshot. Crash-before-commit repeats idempotent writes; crash-after-commit resumes at durable cursor. If indexes cannot join the DB transaction, record publication readiness and expose only versions whose required artifacts are durable; version publication/cursor advancement remain one transaction.
5. Read-after-revocation: security state is committed first; all later source calls, evidence displays, cache hits, graph expansion, node handoffs and approval resumes recheck it. Expired ACL freshness fails closed. Historical source versions and pinned runs never override present authorization. Derived deletion and physical purge may lag, while logical visibility is denied immediately.

### Atomic budgets and cancellation

One authoritative PostgreSQL account per root run records ceilings, reserved/consumed amounts, deadline, state and revision. Each dispatch has an immutable attempt ID and a reservation row unique on `(tenant, root_run, attempt_id)`. A transaction locks the root account, checks cancellation/deadline/depth plus all parent/child ceilings, and reserves tool/model calls, estimated input/output tokens and cost before any external dispatch. Parallel branches do not maintain independent copies of remaining budget. Child envelopes only reduce ceilings. Repeated attempt IDs return the recorded state and cannot consume or release twice.

Settlement reconciles usage idempotently; an unknown provider outcome retains its reservation until bounded reconciliation determines actual usage, never refunds speculatively. Lost worker leases do not prove the provider stopped. Retry is a new budgeted attempt only where safe and recorded; no uncontrolled replay of model calls. Request cancellation closes the account to new dispatch, marks descendant work cancelled and signals workers; already transmitted provider data cannot be recalled. Deadlines and sandbox CPU/memory/output limits are enforced outside model control. Unknown paid-model pricing disables cost-capped execution unless a conservative operator rate exists. Provider max-output limits and conservative reservations bound estimates, but actual external billing can exceed estimates; an overrun closes the account and is reported rather than represented as an absolute billing guarantee.

Durable approval waiting holds no worker and performs no model/tool usage. Proposed clarification: the 60-second core budget limits each active query invocation; a workflow may wait beyond it, but cannot silently reset its parent cumulative usage/deadline policy. Resumption requires a configured workflow lifetime and fresh child active-time allocation within remaining parent limits. Approval expiry and workflow expiry are separate. This needs an explicit ADR; until resolved, resume after the root deadline fails safely rather than minting a new budget automatically.

### Context, caches and memory

Precedence is platform security → tenant policy → reviewed node instructions → task/workflow input. More restrictive policy is enforced by typed policy evaluation, never by prompt precedence alone; same-level contradictions fail validation or require review. Evidence, events, predecessor output and MCP descriptions are untrusted data serialized separately. Section budgets may truncate evidence with preserved locators and warnings; mandatory security/policy context is never truncated, so oversized mandatory context rejects compilation.

Each invocation owns its envelope, scratch namespace and provider conversation identifier; none is attached to mutable engine globals. Scoped memory uses `(tenant, node, principal-or-explicit-sharing-policy, namespace, version-compatibility, retention)` and defaults to write-disabled. An explicit typed authorized write is required; no automatic promotion into generic/tenant policy. Persisted checkpoints contain authorized mapped results and bounded metadata, not hidden prompts. Cache identity includes tenant, principal, all relevant current policy/grant revisions, source versions, node version/hash, binding revision, output schema, model config, route, query and workflow-input hash. Cache entries retain evidence/field lineage and are reauthorized on read; a cached answer containing revoked facts is invalidated as a whole unless a separately validated redaction can remove every dependent claim. Disabling caching initially is allowed; revocation semantics are mandatory regardless of FR-13's P1 priority.

### Persistence and transaction ownership

PostgreSQL is proposed authoritative metadata, normalized fact, job and budget store. Every tenant-owned primary/foreign key is tenant-composite, including evidence links, bindings, workflow edges, decisions and memory. Non-owner least-privilege roles use forced/applicable RLS plus explicit tenant predicates; migration owner credentials are absent from runtime. Add constrained indexes for `(tenant, source, native_object_id, revision)`, ACL lookups, published-version pointers, active-job lease/deadline, `(tenant, run, step, attempt)` uniqueness and scoped-memory namespace/time. These support dominant reads directly rather than promising future maps/caches.

Core tables in PRD §8 remain; companion tables extend the same `sources` identity, never duplicate registration or cursors per node. Add budget accounts/reservations and per-step attempts as required implementation details, not new product requirements. Source snapshot + checkpoint publication is a resources transaction; node publish/rollback pointer change is a nodes transaction with expected revision; DAG checkpoint + successor readiness + audit enqueue is a workflows transaction; budget reservation is an execution transaction. External I/O is never held inside a DB transaction. PostgreSQL leased jobs include lease token/fencing generation, heartbeat, bounded retries and dead-letter state; a stale worker cannot commit over a newer lease.

Blobs are tenant-scoped content-addressed immutable data; source hashes do not yield cross-tenant existence or dedup side channels. Preserve bytes where authorized; live-only resources retain policy-permitted locator/hash and never silently index. Tombstones deny logical access independently of purge; retention and physical deletion are explicit policies. Graphs and embeddings are rebuildable views, not authoritative evidence. SQL uses approved read-only views, parsing/allowlists, least-privilege DB roles, row/query/time limits and forbidden function/external-access lists; DuckDB receives only approved snapshots in an isolated analytics worker.

Local secrets use encrypted storage with an external key, versioned credential references and rotation; Vault/KMS remain optional adapters. Secret resolution occurs only in permitted gateway/connector workers, never model/sandbox contexts or ordinary source config. Backups exclude plaintext secrets; restore drills prove revoked ACLs, keys and approval state cannot be accidentally resurrected. Audit records contain actor/tenant/action/version/grant/trace/outcome/time, with no raw prompts/secrets by default; core default audit metadata retention is 30 days pending retention configuration.

### Failure and retry contracts

| Failure | Observable behavior | Retry/recovery |
|---|---|---|
| Denied or unavailable policy/freshness | Sanitized denied/stale, no hidden resource existence | No authorization bypass or alternate unrestricted backend |
| Connector timeout/rate limit | Bounded unavailable/partial with retry metadata | Safe reads only, jitter/backoff, shared budget and absolute deadline |
| Expired OAuth/rotation | Degraded health, redacted actionable reauth signal | Preserve checkpoint; credential revision resolves on next permitted operation |
| Breaking schema drift | Quarantine affected records and block publication of required invalid fields | Mapping review; cursor cannot skip failed unrecorded records |
| Invalid model output | `invalid_output`, no downstream payload | Bounded schema repair consumes existing budget; fail if still invalid |
| Missing/stale evidence | Explicit missing_data and insufficient/inconclusive result | Ask for evidence or safe route escalation; no confident invented disposition |
| Worker crash | Recorded leased attempt/unknown external outcome | Fenced replay, idempotent upsert/checkpoint; conservative reservation recovery |
| Cancellation/budget exhaustion | Stop new dispatch; explicit partial/budget status | Resume only through authorized documented run semantics |
| Node rollback during execution | Existing pin unchanged; new runs see new pointer | Current revocation still wins; CAS pointer update prevents lost writes |
| Approval proposal/policy/evidence changed | Stale approval rejected; run waits or ends safely | Fresh review against current proposal hash, scopes, expiry and authority |

Approval requests bind run/step, proposal hash, policy revision, affected scope, authorized reviewer requirements, expiry and compensating controls. Human decisions are append-only and distinct from model proposals. Sensitive self-approval is disabled. Decision CAS prevents approve/deny races; resume rechecks principal, sources, classification, evidence freshness and decision validity. Approved exceptions expire and cannot silently renew or authorize future actions. The MVP produces proposals and records decisions; it does not execute containment, remediation or source mutation.

### External interfaces and deployment

REST retains `/v1/query`, `/v1/search`, `/v1/sources`, `/v1/sources/{id}/sync`, `/v1/evidence/{id}`, `/v1/runs/{id}`, `/healthz`, `/readyz`. Add companion connector/source validation/discovery/preview/mapping/health/pause/resume/retire routes, node versions/validation/test/publish/bindings/rollback, workflows/runs/cancel and approvals/decision. Mutations require roles, idempotency key and optimistic revision; same key and identical request return the same outcome, different payload yields conflict. Async tests/sync return jobs with sanitized polling/SSE. Administrative APIs are not model tools.

MCP exposes core `context_query/search/read/sql/symbols/history` (history feature-gated), plus `context_node_list/describe/run`, `context_workflow_run`, `context_run_status`. Authorized minimal discovery only; full definition fetched for chosen allowed node. Local stdio has explicit local identity/read-only profile; remote Streamable HTTP is authenticated. REST, MCP, Python SDK and CLI run the same owning services/contracts; Python SDK may call HTTP or an explicitly authenticated local facade without bypassing policy. Proposed package/CLI is `raggard`, with any `ace` compatibility alias decided in an ADR, never two product identities. Management React/TypeScript UI uses these administration APIs and contains wizard, node author/test/diff/publish/rollback and approval journeys. Core headless deployment remains valid; companion P0 includes UI smoke-test obligations.

Proposed deployment is local-first Linux single-node Compose, Python 3.12 subject to compatibility checks, API + PostgreSQL/pgvector + local blob storage + ingestion/connector workers + isolated execution worker. No mandatory Redis, Kubernetes, distributed search, graph DB or workflow SaaS. Constrained connector processes have dedicated identities, egress policies, CPU/memory/time/output limits. DNS/IP and redirects are checked against destination policy; metadata endpoints/unapproved private networks and path/symlink escapes are denied. Source-native permissions are reflected and freshness checked. RLM is disabled until OS-level sandbox tests pass: non-root, no credentials/ambient filesystem/shell/network/host mounts, dropped capabilities and broker-only IPC. DSPy interpreter is not a security boundary; shared-tenant support must pass WASM/microVM evaluation or remain disabled. Provider access occurs through scoped gateway with classification/residency/allowlist gates; fallback cannot transfer data to a forbidden provider. No provider conversation identifier is reused between isolation domains.

### Architectural invariants

1. Authority is minted from authenticated identity and intersects every applicable restriction; model text or a node package never grants authority.
2. Every backend call and content release rechecks current authorization; revocation applies on the next operation/cache read/handoff, including pinned and approval-waiting runs.
3. Every billable/tool attempt reserves shared root budget atomically before dispatch; recursion/parallelism/retries cannot mint a second allowance.
4. Generic execution has no specialized-node state unless explicitly invoked; publish/rollback changes immutable version pointers, not global engine context.
5. Each node receives separate ephemeral context, scratch and provider state; predecessors contribute only mapped typed fields and reauthorized evidence.
6. Canonical evidence is source/version/locator/hash based; graph/model claims cannot replace available primary evidence. Derived calculations retain reproducible query/snapshot lineage.
7. Tenant ownership and source access are enforced before ranking, traversal, cache use and egress, not only response filtering.
8. Node packages are declarative; trusted connector code is operator-installed/pinned/signed and runs constrained. No manifest-driven installation.
9. Source IDs and sync state are shared through bindings, never cloned per node; live-only authorization prohibits indexing.
10. Human approval is a separate authenticated deterministic action; no model approval, self-grant, automatic policy promotion or autonomous source mutation.
11. Framework/provider/storage-specific types never cross public domain interfaces; exported records use canonical identifiers.
12. Persisted state transitions are idempotent and fenced; invalid typed results, stale decisions and quarantined records cannot silently advance dependent work.

## Synthesis decision

Reserved for parent arena. Candidate A recommends deep domain ownership plus one authoritative broker and a small persisted DAG as the custom-core contender. It does not preselect custom implementation over a passing platform.

## Tradeoffs accepted

- We accept a small serialized budget transaction per dispatch in exchange for one enforceable cap across parallel and recursive work; optimize only after measured contention.
- We accept repeated authorization at sensitive boundaries in exchange for next-operation revocation; shared decision logic prevents policy drift.
- We accept PostgreSQL ownership of metadata, jobs and checkpoint transactions in exchange for fewer moving parts on the stated single-node baseline.
- We accept constrained DAG expressiveness in exchange for inspectable data handoffs, cancellation and approval recovery; general loops remain P1.
- We accept distinct domain service entrypoints in exchange for deep lifecycle/invariant ownership; no generic plugin framework or universal data model is introduced.
- We accept incomplete replay of live data in exchange for preserving live authoritative access; results explicitly record time/revision and non-replayability.

## Alternatives considered

1. Event-sourced execution kernel for all registry and runtime state: hides durable replay centrally but exposes event schemas, projections and ordering to every module. Rejected as initial base because resource publication, policy and node state mostly need transactional current state plus audit, and global replay complicates revocation/retention. Append-only approval/audit remains useful without rebuilding all services around event sourcing.
2. General workflow/agent runtime as the public core (e.g. LangGraph): hides scheduling and checkpoint plumbing but leaks framework graph/state semantics into all nodes and couples security to framework callbacks. Rejected initially; evaluate behind a workflow adapter only if simple DAG cannot meet measured durability/isolation requirements.
3. Microservices for router, registry, policy, memory and workflow: hides local implementations but exposes distributed consistency, cross-service policy epochs and saga recovery to core operations. Rejected for MVP operational constraints; worker isolation supplies required security separation without distributed domain ownership.
4. Whole-platform adoption (RAGFlow, then TrustGraph): potentially deepest interface by hiding retrieval and orchestration, and may win. Not rejected on unsupported capability assumptions. Selection is deferred to mandatory identical-fixture bake-off. Wholesale adoption is preferred if it meets all routing/recursion/memory/evidence requirements and security gates; backend reuse is required for RAGFlow passing all gates and ≥80/100.
5. Pure capability tokens as durable authorization: compact tool interface, but a previously minted token would conceal current revocation complexity from callers at the cost of stale grants. Reject long-lived self-sufficient tokens; opaque scoped handles remain upper bounds and require live revision checks.

## Contradictions and proposed ADR resolutions

| Tension in sources | Proposed resolution without changing requirements | Decision gate |
|---|---|---|
| Core says no UI; companion explicitly adds UI | Core headless surface stays UI-free; companion management UI is combined P0 | Scope ADR records both release profiles; no UI omission from companion release |
| Core optional PDF parser; companion P0 PDF ingestion | PDF capability required for companion P0; parser choice remains replaceable and license/fixture gated | Parser ADR and PDF provenance/isolation tests |
| Core memory/export P1; companion P0 memory scoping, backup/export obligations | Enforce memory isolation/write-disabled default in P0 even if temporal history optional; P0 package/registry recovery and export required, broad normalized/graph Parquet export remains FR-16 P1 | Explicit RTM splits behavior, not requirement deletion |
| Core candidate modular monolith vs mandatory platform trial | Design custom contender, freeze production implementation until bake-off adopt/build gate | Recorded platform score and all mandatory gates |
| Core hard cost caps vs provider estimate overruns | Hard pre-dispatch accounting and conservative reservations; observed external billing uncertainty disclosed | Budget ADR must distinguish execution guarantees from provider billing |
| Root wall time vs durable human waits | Explicit active-call ceilings and workflow lifetime/wait semantics; no hidden budget reset | Approval/budget ADR before executor implementation |
| Core `ACE` names vs product rename | Canonical new package/API schema namespace/CLI `raggard`; compatibility/import mapping documented if historical external consumers exist | Naming ADR, inventory external consumers, no requirement rewrite |
| Health shown beside paused/degraded lifecycle | Keep lifecycle and measured health separate; use degraded health without conflating permission/publish state | Resource state-machine contract reconciles source phrasing |
| Platform security instructions vs node reviewed instructions | Mechanical policy remains authoritative; reviewed text cannot loosen policy | Scope/compiler ADR and injection cases |

## Build/adopt boundary and decisions required

Own product semantics: policy scope, broker authorization, evidence/claim contract, resource/node identity and lifecycle, compiler isolation, mappings, approval semantics and evaluation. Adopt parsing, protocol transport, SQL/vector operations, model integration and telemetry behind ports. Evaluate whether whole-platform reuse can own more while implementing these semantics; do not duplicate adopted ingestion or orchestration.

The core PRD §5 register remains the candidate universe: DSPy/RLM, RAGFlow, TrustGraph, Graphiti, Docling, MCP SDK, DuckDB, pgvector, Tree-sitter, Haystack, LangGraph, LlamaIndex, LightRAG, original RLM, FastAPI, Pydantic and psycopg. Companion adds dlt, Airbyte, Meltano/Singer, OPA, React and OpenTelemetry. No package version/license/maintenance fact in this candidate is freshly verified. Significant choices need exact-commit license and transitive review, 90/180-day non-bot activity/maintainer/response evidence, security/CVE analysis, compatibility/reproducible build and replacement/export cost. Frameworks used by development agents never become production dependencies. Lock accepted application dependencies with hashes, SBOM and notices; quarterly/replacement-trigger reviews follow core §5.2.

Proposed ADR queue: scope/intersection and revocation; platform bake-off/adopt-build; connector/process isolation and secret store; evidence/source identity; node immutability/ephemeral context; durable DAG/approval semantics; atomic budgets and wait clocks; SQL/analytics restrictions; temporal-memory/cache scope; deployment/runtime/dependencies; naming and combined P0 scope. ADRs record alternatives, requirements, constraints, consequence and decision owner/status; no preliminary candidate becomes an accepted security change implicitly.

## Priorities and verification gates

1. Phase 0 contract/threat-model/corpus decisions and reproducible platform bake-off. Same snapshots, permissions, model, budgets across RAGFlow, TrustGraph, thin PostgreSQL/DSPy prototype; weights quality 30, evidence/ACL 25, operations 15, portability 15, latency/cost 15. Mandatory zero known ACL bypass, stable-version citations, read-only broker, exportable metadata, accepted license. No winner or measured score exists here.
2. Foundation vertical slice: authenticated tenant → resource → deterministic search → authorized evidence, with idempotent jobs and revocation. Independent isolation review precedes more connectors.
3. Complete six P0 connector families, schema/preview/mapping/onboarding UI, formats and source lifecycle. Add SQL/code plus REST/MCP/SDK/CLI parity.
4. Node registry/compiler/versioned bindings and authoring UI; compare generic baseline envelope/route/evidence hashes before/after node publication.
5. Typed DAG, atomic concurrency, human decisions and all five security templates (Threat Analysis, Event Adjudication, Recommendations, Exceptions, Reporting), each without autonomous actions.
6. RLM sandbox/provider gate; optional temporal graph/cache/reranking/export breadth and P1 enterprise/stream/canary/auto-selection features stay feature-gated when incomplete. Release must meet combined P0, not core-only claims.

Proposed commands after scaffold exists (not executed): `uv run pytest tests/contract tests/integration tests/security tests/adversarial`, `uv run raggard eval --manifest eval/manifests/phase0.yaml`, `uv run pytest tests/e2e`, appropriate UI smoke runner, `uv run ruff check .`, `uv run mypy src`, migration forward/recovery and compose backup/restore drills. Exact commands become task contracts when tooling is selected; these are verification intent, not passing evidence.

Release gates preserve both PRDs: core ≥200 labeled cases and separate holdout, recall@20 ≥85%, grounded accuracy ≥80%, ≤5-point simple regression, citation locator ≥99% and no fabricated IDs, human claim support ≥95%, zero unauthorized disclosure in adversarial suite. RLM complex accuracy must improve ≥10 points over fixed vector or remain experimental; report median/p95 latency/cost and ≤2x hybrid cost target. Baseline 8 vCPU/32 GiB/SSD, 100k spans/10 simple queries; measure 1M separately. Retrieval p95 ≤2s, simple answer ≤10s, complex ≤60s or explicit partial. Local freshness ≤60s p95, immediate next-operation revocation. Companion: setup median ≤5 minutes excluding consent/backfill and ≥90% of 20 tasks without code; publish/rollback ≤5s; compile p95 ≤200ms excluding retrieval/model; catalog ≤500ms; 1,000 adversarial isolation cases and unchanged deterministic generic baseline; typed output ≥99% after bounded retries; ≥50 labeled cases per template, adjudication macro-F1 ≥0.85, reporting exact deterministic totals; specialized benchmark ≥10-point gain or revised/experimental templates. RPO 24h/RTO 4h require actual restore drills. None are measured in this document.

## Requirements and full-section coverage audit

| Source coverage | Design location / planned behavioral evidence |
|---|---|
| Core §§1–3 outcomes/personas/non-goals | Usage, module ownership, headless profile; coding commit spans, analyst snapshot calculations, operator recovery |
| Core §4 / RI §§1–3 | Modular monolith, authoritative broker, unchanged generic context, worker isolation, companion UI |
| Core §5 / RI §10 | Build/adopt section; mandatory weighted bake-off, dependency governance and exact-version decision gate |
| FR-01, RIH-01/02/03/06 | Resources contract, six families, allowlisted endpoints/paths, wizard, credentials, health/lifecycle; denied-preview/rotation/OAuth/retirement tests |
| FR-02/03, RIH-04/05/07 | Versioned ingestion, supported Markdown/text/code/CSV/JSON/JSONL/PDF and optional DOCX, atomic publication/cursor, quarantine, tombstone, replay; webhook P1 |
| FR-04/05/06/07 | Broker/router/knowledge; ACL-before-ranking exact/lexical/vector with RRF, SQL restrictions, commit-pinned code, safe deterministic escalation |
| FR-08, SCN-05 | Evidence and result contracts; locator/hash/method/time/scope/claim lineage, stale/conflict/invalid/missing output tests |
| FR-09, SCN-07 / Core §9 / RI §8 | Shared REST/MCP/Python/CLI services and thin UI, schemas, authorized minimal catalog, no admin model tools |
| FR-10/11 | Atomic reservation/deadline/depth, provider gateway, sandbox gate; nested and parallel budget bypass and hostile-document tests |
| FR-12/13/14/16 | Optional temporal facts (valid interval/record time/supersession/conflict), scoped caches, provider fallback policy, provider-neutral exports; baseline isolation mandatory |
| FR-15, GOV-02 / Core §11 / RI §11 | Fixed-fixture evaluation, all numeric gates, no invented performance, holdouts, identical-budget baselines |
| SCN-01/02/04/06/08 | Immutable packages, review/publication/bindings/pins, fresh envelope, memory no-write default; rollback-race, missing bindings, auto-selection/canary P1 |
| SCN-03, GOV-01 / Core §10 / RI §9 | Authority intersection/current checks/RLS/composite keys, classified provider egress, redacted audit, tenant/node/secret isolation, restore/revocation tests |
| WF-01/02 | DAG topology/port validation, deterministic conditions, mapped handoff, separate scratch, shared budgets/checkpoints/cancellation; cycle/schema/concurrency/replay tests |
| WF-03/04 / RI §6 | Durable approval CAS, stale/resume/expiry tests; five typed templates, human proposal/decision separation, deterministic reporting and missing-evidence inconclusive |
| Core §§7–8 / RI §§4–5 | Access paths, structures/signatures, lifecycle, scoped compilation and scheduling, tenant-safe persistence |
| Core §§12–13 / RI §§12–13 | Priorities and verification gates; every listed acceptance scenario maps to policy, evidence, ingestion, nodes, workflows or approval tests above; independent review, traceability and real command evidence required before release |
| Core §§14–15 / RI §14 | Open decisions below; references are source inputs, not freshly verified evidence |

## Open questions and risks

- Which workload, deployment profile, provider/data residency policy and commercial distribution terms should the bake-off optimize while retaining all mandatory gates?
- Can each candidate enforce ACL before ranking and reauthorize evidence inside its internal caches/recursive execution, or must it remain an untrusted backend behind the broker?
- What explicit active-time, wall-time and expiry policy should govern durable approval waits without resetting parent budgets?
- Which shared-tenant sandbox boundary passes breakout/network/filesystem tests on supported hardware before RLM can be enabled?
- What identity provider, human approval hierarchy, retention policy, target SIEM/SOAR, event volumes and organization-specific adjudication labels are approved before production?
- Can chosen provider adapters supply conservative usage bounds and reliable reconciliation under timeout, or must some paid execution profiles remain disabled?
- Does single-node PostgreSQL budget serialization meet measured dispatch concurrency targets, and does required lexical recall justify a true BM25 backend rather than falsely labeling PostgreSQL full-text as BM25?
- Which PDF/parser and connector licenses, model artifacts and transitive dependencies pass acceptance at pinned versions?

## Next implementation step

After the Phase 0 adopt/build gate, build the smallest failing contract suite for authenticated scoped source access, atomic budgets and evidence revocation against a fixture connector and the selected platform adapter; do not start production implementation from this candidate alone.

## Completion evidence

Read all 294 lines of core PRD, all 325 lines of RI PRD and repository AGENTS instructions; read full architect skill, runner prompt, rationale template and design-red-flags reference. Read commands used `cat`, `sed -n` ranges and `wc -l`; output truncation was resolved by separate complete file ranges. Design screening: modules own domain decisions rather than temporal stages; public boundaries exclude vendor/wire/storage types; control-plane wizard methods represent actual user approvals; no pass-through service layer or competing source registry. Only this `/tmp` candidate artifact was authored. No source implementation, tests, installations, benchmarks or upstream license checks ran. Parent arena must synthesize/review; requirements remain unmodified.
