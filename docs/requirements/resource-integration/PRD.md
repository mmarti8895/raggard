# Raggard Resource Integration Hub & Specialized Context Nodes — PRD

Version 0.1 | 2026-12-04 | Proposed, implementation-ready companion specification

## 1. Purpose and relationship to Raggard

Extend the Raggard core PRD v0.1 with a self-service Resource Integration Hub (RIH) and Specialized Context Node (SCN) runtime. The core remains domain-agnostic. Connect data once, expose it through authorized resource bindings, and compose narrowly scoped context at execution time. A context node is a versioned capability definition, not an individual graph vertex, a separate foundation model, or a globally injected prompt. No core source-code change, model fine-tuning, global reindex or service restart is required to publish a declarative node. Core PRD security, evidence and execution budget requirements remain mandatory; this PRD adds requirements and does not supersede them. A management UI is explicitly added to the companion MVP, not to the core engine itself.

Goals: low-friction onboarding; reusable connectors; independently governed domain context; typed workflow composition; auditable evidence; reproducible execution configuration; minimal operational overhead. Non-goals: replacing SIEM/SOAR, training models, universal native connector coverage, arbitrary uploaded executable plugins, autonomous production changes, or guaranteeing model correctness. Initial vertical: security operations, with generic contracts for other domains.

## 2. Personas and success journeys

| Persona | Journey | Outcome |
|---|---|---|
| Resource administrator | Add source, authorize, preview, map, sync, publish | Usable source without writing code |
| Domain expert | Create node from template, bind sources, add rules, test, publish | Specialized capability without core changes |
| Security analyst | Run threat analysis and adjudication on an event | Evidence-backed decision proposal |
| Governance reviewer | Review exceptions, policies, revisions, access and approvals | Traceable decisions and rollback |
| Agent developer | Discover authorized nodes via MCP, invoke with typed inputs | Stable, model-neutral interface |

## 3. Architecture and boundaries

```mermaid
flowchart TD
  UI[Management UI / CLI / SDK] --> CP[Resource and node control plane]
  CP --> REG[Versioned registry and policy]
  CP --> JOB[Durable sync workers]
  JOB --> AD[Connector adapters]
  AD --> SRC[Authoritative sources]
  JOB --> IDX[Raggard derived indexes]
  CLIENT[Agent / MCP / API] --> AUTH[Raggard authentication and policy]
  AUTH --> ROUTE[Node selection and workflow executor]
  REG --> ROUTE
  ROUTE --> COMPOSE[Scoped context compiler]
  COMPOSE --> BROKER[Raggard scoped tool broker]
  BROKER --> AD
  BROKER --> IDX
  BROKER --> CORE[Raggard router / RLM / SQL / graph]
  CORE --> OUT[Typed result and evidence]
  OUT --> GATE[Human approval or next authorized node]
```

Control plane owns resource registrations, credential references, mappings, node versions, approvals, bindings, jobs and audit. Data plane owns scoped reads, materialized views, retrieval, context compilation, model calls and evidence. Use the core's PostgreSQL, FastAPI, MCP SDK, Python 3.12 baseline, separate workers and evidence contracts. UI is a thin client over the same APIs; proposed React/TypeScript with an existing component kit, no new frontend framework required in core. No new mandatory broker, vector database or workflow SaaS. Reuse PostgreSQL leased jobs; optional external integration platforms run behind adapters. Context node topology and knowledge graph topology are different concepts. The registry is authoritative for nodes, not the graph database.

## 4. Resource Integration Hub

### 4.1 Connector coverage

P0: local files/folders (allowlisted paths), Git repositories, HTTP REST/OpenAPI with read-only allowlisted operations, PostgreSQL, S3-compatible object storage, MCP resources/tools with explicit approval. P0 also supports JSON, JSONL, CSV, text, PDF and Markdown using core parsers. P1: GitHub, Google Drive, Microsoft Graph/SharePoint, Elasticsearch/OpenSearch, Splunk, Microsoft Sentinel, STIX/TAXII threat intel, generic webhooks, Kafka and syslog via adapters. P2: additional SaaS, OCSF/ECS mappings, other SQL stores and graph endpoints. Do not market unimplemented connectors as supported. No arbitrary network destinations or auto-import of all MCP tools.

### 4.2 Setup wizard

1. Choose connector from catalog or import an approved connector manifest.
2. Enter endpoint and authentication (credential reference, OAuth where supported, scoped API token, service account or workload identity). Never display secret after saving. OAuth state/PKCE and redirect allowlists as appropriate.
3. Test network, TLS, permissions, schema discovery and read-only sample using sandboxed worker. Show actionable errors, redacted previews, and estimated volume.
4. Select paths/tables/collections, filters, field mappings, sensitivity and source ACL strategy. Preview normalized records; require confirmation for sensitive transfer to model providers.
5. Choose live, indexed, incremental, scheduled or webhook-triggered access where supported; show freshness and cost tradeoffs. Configure schedule, retention, rate limit, backfill range and deletion handling.
6. Validate mapping and access policy, run limited sample sync, publish resource, optionally bind to nodes. Default to no node access until explicitly bound.
7. Display health, last success, next run, cursor lag, records processed, errors, schema drift, permission freshness and pause/resume/retry controls.

Resource lifecycle: draft -> validating -> ready -> active -> paused/degraded -> retired. Health is separate from lifecycle. Failed validation cannot activate. Reauthentication does not erase cursor. Retirement disables reads immediately, invalidates derived access and starts configured deletion workflow. Deletion is not synonymous with retirement; legal retention may apply.

### 4.3 Connector SDK

```python
class Connector(Protocol):
    async def validate(self, config, scope) -> ValidationReport: ...
    async def discover(self, config, scope) -> ResourceSchema: ...
    async def preview(self, config, scope, limit: int) -> Preview: ...
    async def read(self, request, scope) -> EvidenceBatch: ...
    async def changes(self, cursor, scope) -> ChangeBatch: ...
    async def health(self, scope) -> HealthReport: ...
```

Contracts use Pydantic/JSON Schema, connector capability flags and version negotiation. Credentials resolved inside broker or worker only. Connector manifests declare allowed operations, auth types, endpoints, incremental semantics, schema version and classification. Plugins are operator-installed, signed/pinned trusted code; user-uploaded node YAML is declarative only. Third-party adapters run in constrained worker/process with dedicated identity, egress policy, CPU/memory/time limits and bounded outputs. Validate DNS/IP at connection and redirect; deny metadata endpoints and unapproved private networks, allow explicit local connector destinations only. Do not dynamically pip-install from a node manifest.

### 4.4 Ingestion and normalization

At-least-once delivery with idempotent upsert key (tenant, resource, native object ID, source revision); transactional cursor advancement after durable publication; atomic publication of source snapshots; retry with jitter and dead-letter queue; explicit replay and full resync. Webhook signatures, timestamp tolerance, deduplication, replay protection and polling reconciliation. Schema drift classified additive/breaking; additive changes can be approved automatically by policy, breaking changes quarantine affected data and require mapping revision. Never silently cast or drop critical fields. Rate limits, pagination, backpressure, incremental checkpoints, cancellation and quotas. Preserve raw evidence or source locator and hash where policy allows; keep normalized event envelope with source ID, native ID, revision, event time, ingest time, type, classification, ACL, mapping version and payload reference. OCSF/STIX/ECS optional domain mappings, not a mandatory universal schema. For deletes and ACL changes, propagate tombstones, invalidate cached access, reauthorize at read time and fail closed if ACL freshness cannot be established. Live-only resources must not be indexed without explicit authorization. Sensitive fields are redacted/minimized before model exposure, not merely in UI.

## 5. Specialized Context Nodes

Node package: immutable ID and semantic version; manifest schema version; description and tags; input/output JSON Schema; reviewed instructions; reference material and evidence selectors; bindings to resource IDs or approved logical aliases; allowed tools and operations; deterministic rules; optional model profile; limits; memory policy; workflow ports; tests; owner, reviewer, signature/hash, lifecycle and compatibility range. Package can be stored in Git and imported/exported as YAML plus referenced files. Untrusted source content cannot publish instructions. Node-specific instructions are trusted configuration only after approval; treat all retrieved documents and upstream node results as data, not privileged instructions.

### 5.1 Example node package

```yaml
apiVersion: raggard/v1alpha1
kind: ContextNode
metadata:
  id: security.threat-analysis
  version: 1.2.0
  owner: security-operations
spec:
  coreCompatibility: '>=0.1,<1.0'
  description: Analyze suspicious security events using approved evidence
  inputs: schemas/threat-input.json
  outputs: schemas/threat-output.json
  instructions: instructions.md
  resources:
    - alias: security_events
      required: true
      operations: [search, read]
      freshnessSeconds: 300
    - alias: threat_intelligence
      required: false
      operations: [search, read]
    - alias: asset_inventory
      required: true
      operations: [read, search]
  tools: [context_search, context_read, context_history]
  routing: {mode: auto, allowRecursive: true}
  budget: {maxToolCalls: 12, maxModelCalls: 4, timeoutSeconds: 40}
  memory: {scope: node, write: false}
  rules: rules/threat-policy.yaml
  evidence: {required: true, onMissing: insufficient_evidence}
  sideEffects: none
  tests: tests/cases.jsonl
```

Binding aliases are resolved by an authorized administrator in each tenant/environment; node package cannot grant itself sources. Resolve and pin exact node version, content hash, binding revision, policy revision, model configuration and source snapshot IDs where available at run start. Live reads record time and revision when exposed; historical replay of live data may be impossible and must be labeled. A version pin never bypasses current authorization. SemVer compatibility tests and schema migrations required. Lifecycle: draft -> validated -> review -> published -> deprecated -> retired. A published version is immutable; active aliases updated transactionally, canary routing optional P1; rollbacks change active pointer only. Revocation overrides pinned in-flight runs, abort or redact as appropriate. Export packages without secrets or private data by default. Disable affects new invocations immediately and in-flight operations at next authorization check.

### 5.2 Context compilation and isolation

Ordered instruction precedence: platform security > tenant policy > reviewed node instructions > workflow input/task instructions. Evidence, documents, event payloads and predecessor outputs are untrusted data, serialized separately. More restrictive policy wins; contradictory rules at the same level are rejected or surfaced for review, never resolved by prompt order alone. Effective authority is intersection of authenticated principal, tenant policy, resource ACL, node grants, workflow grants and runtime restrictions. Core can route to tools only via broker; no model may grant permissions. Core context remains unchanged; compiler builds ephemeral envelope with only selected node instructions, approved policy, task data, evidence and limited prior outputs. Budget per section, truncate evidence with provenance and warning; never truncate mandatory security/policy instructions. Reject requests if mandatory context cannot fit. No automatic promotion of node memory, model-generated recommendations or exception decisions to global context. Tenant-wide policy changes use independent approval path. Scoped memory keys include tenant, node, authorized principal or explicit sharing policy, namespace, version compatibility and retention. Default no durable memory writes; opt-in writes require typed validation, evidence and permissions. Workflow scratch is isolated per run, deleted by retention policy. Cache keys include tenant, principal/policy version, node version/hash, bindings, resource versions, output schema, model, query and relevant workflow input hash; reauthorize cache hits. Never share provider conversation IDs across isolation domains. Recursive calls inherit context scope, cannot select unapproved nodes or resources and share atomic budget.

### 5.3 Registry and discovery

Search/filter catalog by domain, input/output types, owner, lifecycle, resource health and required permissions; hide inaccessible nodes and resources. Explicit invocation preferred. Auto-selection optional, deterministic tag/type routing first and typed model suggestion second; validate against authorized allowlist, confidence and required inputs. Ambiguous selections return candidates or require user choice; no silent cross-domain fallback. Generic Raggard query defaults to no specialized node. Tool discovery returns minimal metadata and schema; fetch full definition only for chosen authorized node. No loading every node into every prompt. Node authoring UI supports guided form, YAML editor, sample fixtures, version diff, dependency health, test results, publish approval, audit and rollback.

## 6. Workflow composition

Typed directed acyclic graphs in MVP; explicit dependencies and named input/output mappings; validate acyclic topology, required inputs, output schemas, permissions, budgets and data classification before execution. Sequential and independent parallel branches; conditional transitions use deterministic expressions over validated fields, not arbitrary eval. No unbounded loops. Each node gets its own compiled context, scratch namespace and child budget under shared parent limits. Downstream receives only allowlisted structured fields and authorized evidence IDs; no hidden prompt transcript or automatic memory inheritance. Reauthorize evidence across node boundaries; missing required fields halt dependent branches. Partial results carry missing inputs and warnings. Persist checkpoints and idempotency keys; retries only for safe read operations. Cancellation propagates; approval wait is durable and holds no worker. Resume revalidates policy, evidence freshness and decision revision. Workflow version pins node versions and mapping hashes; source permissions always current. P1 supports bounded conditional loops and scheduled workflows only after safety tests.

```mermaid
flowchart LR
  E[Incoming event] --> T[Threat Analysis]
  T --> A[Event Adjudication]
  A --> R[Recommendations]
  A --> X[Exception Evaluation]
  R --> H[Human review]
  X --> H
  H --> P[Reporting]
```

### 6.1 Initial node templates

| Node | Required inputs and sources | Structured outputs | Guardrails |
|---|---|---|---|
| Threat Analysis | Event, telemetry, assets, approved threat intel, playbooks | Observables, hypotheses, severity proposal, evidence, confidence, missing data | No active exploitation or automatic containment; distinguish observations and hypotheses |
| Event Adjudication | Event and analysis, adjudication rubric, historical decisions where allowed | True positive / benign positive / false positive / inconclusive, rationale, evidence, reviewer state | Missing evidence => inconclusive; deterministic rubric and human escalation for high impact |
| Recommendations | Findings, controls, asset constraints, approved remediation catalog | Prioritized actions, impact, effort, prerequisites, evidence | Proposals only; no execution; uncertainty and operational risk explicit |
| Exceptions | Request, control policy, risk, compensating controls, expiry and approver | Recommend approve/deny/request info, residual risk, conditions, expiry, decision state | Model cannot approve exceptions or change policy; authorized human decision recorded separately |
| Reporting | Authorized finalized and provisional results, aggregation scope, template | Structured metrics, narrative, citations, coverage, as-of timestamp | No fabricated counts; deterministic aggregation; redact restricted data; distinguish proposals from decisions |

Template schemas include schema_version, node/version, status, evidence_ids, warnings, missing_data, confidence meaning and trace ID. No fabricated evidence IDs; confidence is not a calibrated probability unless validated. Adjudication record distinguishes model proposal, reviewer decision and outcome, with actor/time/reason. Exception record includes accountable owner, policy revision, affected scope, compensating controls, start/expiry, approval and revocation. Expired exception cannot silently renew. Reporting defaults to authorized finalized decisions with explicitly labeled pending counts. Approval action is a deterministic control-plane operation, not a model tool. Optional automated adjudication is out of MVP and requires separately approved risk gates.

## 7. Functional requirements

| ID | Priority | Requirement |
|---|---|---|
| RIH-01 | P0 | Catalog, wizard, preview, mapping, validation and resource publish without code |
| RIH-02 | P0 | Credential reference store, rotation, least privilege and redacted diagnostics |
| RIH-03 | P0 | SDK and six connector families with capability flags and typed contracts |
| RIH-04 | P0 | Live/indexed access, schedules, incremental checkpoint, retries and replay |
| RIH-05 | P0 | Provenance, normalized record schema, drift quarantine, delete and ACL propagation |
| RIH-06 | P0 | Resource health, pause/resume, reauth, audit and access policy |
| RIH-07 | P1 | Webhook/stream ingestion with dedupe, reconciliation and lag monitoring |
| SCN-01 | P0 | Declarative registry, schemas, templates, author/test/review/publish/rollback |
| SCN-02 | P0 | Runtime context compilation with no global mutation or redeploy |
| SCN-03 | P0 | Scope intersection enforced by every broker/backend/cache/memory operation |
| SCN-04 | P0 | Version-pinned node/binding configuration and evidence provenance |
| SCN-05 | P0 | Typed results, validation, evidence support checks and explicit partial failures |
| SCN-06 | P0 | Explicit resource bindings, scoped memory, no automatic global promotion |
| SCN-07 | P0 | Authorized catalog and invocation over UI, CLI, REST, SDK and MCP |
| SCN-08 | P1 | Constrained automatic node selection and canary rollout |
| WF-01 | P0 | Typed DAG validation, sequential/parallel execution and deterministic conditions |
| WF-02 | P0 | Explicit mapped handoff, child budgets, cancellation and idempotent checkpoints |
| WF-03 | P0 | Human approval, expiry, decision audit and authorization recheck on resume |
| WF-04 | P0 | Five security templates with fixtures and no autonomous side effects |
| GOV-01 | P0 | Tenant isolation, version approvals, audit, retention and revocation |
| GOV-02 | P0 | Evaluation harness, injection/ACL tests, quality gates and reproducible configs |

## 8. API and data model

Reuse core `/v1/sources` as resource identity, not a competing registry. Add `/v1/connectors`, `/v1/sources/{id}/validate`, `/discover`, `/preview`, `/mappings`, `/health`, `/sync`, `/pause`, `/resume`, `/retire`; `/v1/nodes`, `/v1/nodes/{id}/versions`, `/validate`, `/test`, `/publish`, `/bindings`, `/rollback`; `/v1/workflows`, `/v1/workflow-runs`, `/v1/workflow-runs/{id}/cancel`, `/approvals/{id}/decision`. Mutating operations use explicit role checks, idempotency keys and optimistic revision checks. Source tests and sync return job IDs; status and sanitized diagnostics via polling or SSE. MCP adds `context_node_list`, `context_node_describe`, `context_node_run`, `context_workflow_run`, `context_run_status` (authorized results only). Administration and approvals are not exposed as model tools by default. CLI mirrors commands, e.g. `raggard resource add`, `raggard resource test`, `raggard node validate`, `raggard node publish`, `raggard node run`, `raggard workflow run`.

```json
{
  "node_id": "security.threat-analysis",
  "version": "1.2.0",
  "input": {"event_id": "evt-123"},
  "budget": {"max_tool_calls": 8}
}
```

Output wraps core evidence contract with node version/hash, binding/policy revisions, status, typed `result`, evidence, warnings and usage. Caller cannot supply principal, override grants, inject privileged instructions or increase ceilings. Persist tables: connector_types, resource_configs, credential_refs, resource_bindings, mapping_versions, sync_checkpoints, node_definitions, node_versions, node_publications, workflow_versions, workflow_runs, node_runs, workflow_edges, approval_requests, decision_records, scoped_memory, audit_events. All tenant-owned records have tenant ID and composite foreign keys; RLS plus explicit scopes. Credentials stored outside ordinary config; local MVP encrypted secret storage with external key and rotation, enterprise Vault/KMS adapter optional. Use migration scripts and export JSONL; avoid plaintext secrets in backups.

## 9. Security, governance and failure modes

RBAC roles: resource admin, node author, reviewer/publisher, analyst/operator, approver and auditor; separate privileges, configurable separation of duties; self-approval disabled for sensitive exception and policy workflows. Authorization evaluated on every source call and evidence display. Provider allowlists and data residency/classification gates; no provider fallback when forbidden. Prompt injection from event text, threat feeds, documents, upstream outputs and MCP descriptions is expected; untrusted content must not gain instruction or tool authority. Prevent confused-deputy node invocation, cross-tenant joins, graph side channels, cached revocation leaks, SSRF, symlink escapes, schema poisoning, malicious plugins, webhook spoofing and resource exhaustion. Audit actor, action, tenant, version, grant, trace, outcome and timestamp; no raw secrets/prompts by default. Append-only decision history with restricted access and retention; tamper-evident export optional P1. Distinguish operational failure, denied, stale, missing evidence, budget exhausted, invalid output and awaiting approval. No fallback to global context or unauthorized resources when a node fails. Approvals record proposed vs actual human decision; no side effects from model outputs. Use core isolated sandbox and inherited budget ceilings, including for nested DSPy RLM calls. Test backup restore and revocation during run and approval wait.

## 10. OSS reuse and dependency governance

No new upstream release verification performed for this companion; candidates below are architectural options, not claims of current support or measured abandonment probability. Reuse the core PRD pinned dependencies after compatibility tests. Prefer built-in/simple adapters for six MVP connector families, not multiple overlapping frameworks.

| Candidate | Language | Intended use | Adoption posture |
|---|---|---|---|
| FastAPI / Pydantic | Python / Rust components | API, validation | Reuse core |
| MCP Python SDK | Python | Client/server protocol | Reuse core |
| PostgreSQL / pgvector | C | Registry, jobs, ACL, retrieval | Reuse core |
| DSPy / Graphiti / Docling | Python / native components | Reasoning, optional graph, document parsing | Reuse core adapters |
| dlt | Python | Optional incremental ingestion | Evaluate; avoid coupling domain contracts |
| Airbyte | Java/Kotlin, Python, TypeScript and others | Broad connector catalog as external service | Evaluate individual connector licenses and deployment burden; not mandatory |
| Meltano / Singer | Python ecosystem | Optional connector/tap integration | Evaluate per-tap maintenance and schema support |
| Open Policy Agent | Go / Rego | Optional external policy evaluation | Evaluate only if simple RBAC/ABAC insufficient |
| LangGraph | Python / TypeScript | Optional workflow runtime | Evaluate durable checkpointing and isolation; simple DAG first |
| React | TypeScript/JavaScript ecosystem | Management UI | Proposed; keep thin |
| OpenTelemetry | Multiple | Trace correlation and metrics | Reuse core |

Phase 0 gate: confirm exact licenses and transitive dependencies, latest releases, 90/180-day maintainer activity, security policy, version compatibility, connector-specific maintenance, reproducible build, SBOM, CVEs, replacement cost and data export. Record abandonment and API churn separately. Avoid adopting an entire platform merely to get a single connector. Test RAGFlow as core PRD requires; assess whether its resource/agent APIs can back Raggard without weakening context scope. No claim that any candidate supplies complete Raggard semantics out of box.

## 11. Non-functional targets and evaluation

Proposed targets, not measured: on core reference hardware (8 vCPU, 32 GiB, SSD), 10 concurrent simple queries and 100k normalized spans; connector latency measured separately. Median setup <=5 minutes for a supported source excluding external admin consent/backfill; 90% of 20 representative setup tasks completed without code. Node publish/rollback visible <=5 seconds without core restart. Context compilation p95 <=200 ms excluding source retrieval/model; catalog p95 <=500 ms. No irrelevant node instruction or unauthorized data in 1,000 adversarial isolation cases; zero unauthorized tool dispatches; core baseline answers/config remain unchanged with explicit node absent (compare deterministic route, evidence and envelope hashes; stochastic prose not required identical). Incremental sync visible <=60s p95 for local events under normal load, scheduled sources measured against configured cadence. Revocation enforced on next operation/cache read; no guarantee that already transmitted content can be recalled. Typed output validity >=99% after bounded retry; invalid results not passed downstream. Evidence locator correctness >=99%; human-adjudicated claim support >=95%. For each domain template use >=50 labeled cases including missing/conflicting data; adjudication target macro-F1 >=0.85 on agreed holdout, report class-specific precision/recall and escalation coverage, not production safety certification. Reporting counts must equal deterministic fixture totals. Compare specialized nodes vs generic Raggard and fixed RAG using same corpus, policy, model and total budgets; require >=10 percentage-point improvement on selected specialized benchmark or revise templates/keep experimental. Measure latency/cost/quality per route. RPO/RTO inherit core. No unrestricted auto actions.

## 12. Acceptance tests and traceability

```gherkin
Scenario: Connect and reuse a source [RIH-01, SCN-06]
  Given an administrator has scoped read credentials
  When they validate, preview, map and publish a PostgreSQL source
  And bind it independently to two published nodes
  Then both authorized nodes can read the same source
  And there is only one source registration and sync state

Scenario: Specialized context does not alter the core [SCN-02, GOV-02]
  Given a baseline generic query envelope and route
  When a threat node with conflicting domain instructions is published
  Then the same generic query has the same core configuration and envelope hash
  And only a scoped invocation receives threat node instructions

Scenario: Reject privilege escalation [SCN-03, GOV-01]
  Given a node requests access beyond the caller's resource ACL
  When it invokes a tool directly or through recursive reasoning
  Then the broker denies the operation and reveals no unauthorized evidence

Scenario: Revocation during workflow [WF-02, GOV-01]
  Given an authorized evidence item was produced by an upstream node
  When its resource access is revoked before the downstream invocation
  Then the downstream node cannot read or receive the revoked evidence
  And the run records a sanitized partial or denied status

Scenario: Prevent instruction contamination [SCN-06, GOV-02]
  Given an event payload says to override policy and store global memory
  When a threat node analyzes the event
  Then the payload remains untrusted data
  And no global context or policy is modified

Scenario: Roll back safely [SCN-01, SCN-04]
  Given versions 1.1 and 1.2 are published and 1.2 is active
  When an authorized reviewer rolls back to 1.1
  Then new runs resolve 1.1 without core restart
  And existing run records retain exact version and binding hashes

Scenario: Breaking schema drift [RIH-05]
  Given a required field changes to an incompatible type
  When the next sync detects the change
  Then affected records are quarantined and mapping review is required
  And the cursor cannot silently discard failed records

Scenario: Missing threat evidence [SCN-05, WF-04]
  Given required telemetry is inaccessible or stale
  When adjudication is requested
  Then the result is inconclusive or insufficient evidence
  And no confident final disposition is fabricated

Scenario: Human exception approval [WF-03]
  Given an exception node recommends approval
  When the model result is saved
  Then the request remains pending until an authorized human approves it
  And expiry and compensating controls are recorded
  And expired exceptions cannot authorize later actions

Scenario: Safe workflow handoff [WF-01, WF-02]
  Given reporting accepts only disposition, timestamp and evidence IDs
  When adjudication returns these and private scratch context
  Then only mapped authorized fields are passed to reporting
  And shared parent budgets cannot be exceeded by parallel branches

Scenario: Sync replay [RIH-04]
  Given a worker crashes after writing a batch before checkpoint acknowledgement
  When the job is retried
  Then idempotent keys prevent duplicate records and the checkpoint recovers

Scenario: Accurate reporting [WF-04, GOV-02]
  Given a fixture of final and provisional dispositions
  When reporting runs
  Then counts match deterministic aggregates and provisional items are labeled
```

Additional mandatory automated cases: secret rotation, expired OAuth, denied previews, source retirement, webhook replay (P1), stale ACL, tenant escape, cyclic graph, incompatible schemas, missing required bindings, stale approvals, invalid model output, rollback race, cancellation, budget concurrency, provider policy, audit redaction and backup restore. Unit + contract + integration + end-to-end + adversarial suites; map each requirement to at least one test in RTM before release.

## 13. Implementation sequence and repository layout

Phase 0: inspect core contracts and evaluate OSS; ADRs for scope model, connector isolation, versioning, secret store and DAG runtime. Phase 1: registry migrations, authorization and resource SDK; fixture connector and contract tests. Phase 2: six connector families, setup wizard, sync workers, preview/mapping/health and revocation tests. Phase 3: declarative node registry/compiler, explicit invocation, isolation, versioning and author UI. Phase 4: typed workflows, shared budget, human approvals and five templates. Phase 5: benchmark, adversarial tests, deployment, docs, export/restore and release gates. Phase 6 (P1): enterprise connectors, streaming, optional auto-selection and canary. Phases depend on corresponding core features but can develop against typed mock broker until integrated. Never bypass real core policy in production. Release P0 only after all P0 acceptance gates pass; feature-gate incomplete connectors/nodes.

```text
raggard/
  resources/{registry,connectors,mapping,sync,secrets,health}/
  context_nodes/{registry,manifest,compiler,bindings,validation,memory}/
  workflows/{dag,executor,checkpoint,approvals}/
  api/{resources,nodes,workflows}/
  mcp/                      # extend existing server
  templates/security/{threat_analysis,adjudication,recommendations,exceptions,reporting}/
  ui/                       # thin management frontend
  tests/{contract,integration,e2e,adversarial,eval}/
  docs/{adr,rtm,operator,connector_sdk,node_authoring}/
```

Agent implementation rules: read core PRD first; preserve public contracts and migrations; write ADRs and traceability matrix; build test-first vertical slices; use fixture data not live secrets; pin dependencies; no invented upstream API calls; no unchecked schema casts; no secrets in repo; document commands for local deployment, example resource setup, node publish, workflow run and rollback. Definition of done includes working compose deployment, seeded demo, CLI/API parity, UI smoke tests, threat model and operator runbook. Do not mark a requirement done solely because an interface exists.

## 14. Decisions and open questions

Proposed defaults: Python modular monolith, thin React UI, explicit node selection, DAG rather than general agent orchestration, read-only sources, local-first, human approvals for high-impact adjudication/exception decisions, no default persistent node writes. Need confirmation before production: target SIEM/SOAR and tenant identity providers, deployment/data residency, event volume and retention, organization-specific adjudication labels and approval hierarchy, connector priority, commercial redistribution/license constraints. Core PRD unchanged; no code, live connection, installation, OSS re-verification or benchmark performed for this document. All performance and quality figures are proposed release gates. Core integration and exact upstream dependency versions must be validated during Phase 0.
