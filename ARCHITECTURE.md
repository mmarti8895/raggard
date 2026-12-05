# Raggard architecture

Status: architecture direction approved by the repository owner's instruction to execute the approved plan; see [approval evidence](docs/phase0/execution/architecture-approval.json). Phase 0 empirical qualification is in progress. Production implementation still requires RG-GATE-IMPLEMENT; runtime acceptance gates remain unmeasured. Raggard was previously codenamed ACE.

## Purpose and scope

Raggard selects live authoritative reads, exact/lexical/vector retrieval, structured computation, code navigation, temporal knowledge and bounded recursive reasoning through one evidence-backed interface. Specialized nodes add reviewed domain instructions to an individual execution. They cannot mutate the generic engine, grant permissions or persist their execution context globally.

Both PRDs remain the functional sources of truth. The combined P0 includes the companion management UI, six connector families, PDF ingestion, node authoring, typed workflows, human approval and five security templates. The core can also run headless. P1 temporal history, cache, reranking, full portability export, enterprise connectors, streams, automatic node selection, canaries and bounded loops remain separately gated. P0 memory isolation does not require enabling durable memory writes or a graph service.

## Selected design candidate

Use deep domain modules in a Python modular monolith, with separate constrained ingestion/connector workers and an isolated recursive execution worker. PostgreSQL owns canonical metadata, source versions, jobs, budget accounting and checkpoints. Local content-addressed blobs are tenant scoped. The authoritative broker mediates all model tool calls and provider dispatch. A small persisted DAG composes node calls. No universal execution language, microservice mesh or external development orchestration server is required.

This is the custom contender and stable contract architecture. RAGFlow or TrustGraph may replace internal mechanisms if the mandatory platform bake-off proves all gates. If RAGFlow passes all mandatory gates and scores at least 80/100, reuse its ingestion/retrieval API. If it also satisfies routing, recursion, memory and evidence requirements, adopt it wholesale behind the public contracts. Do not build duplicate mechanisms to preserve this diagram. The platform decision remains open until measured evidence exists.

```mermaid
flowchart TD
    Client[UI CLI SDK MCP REST] --> Gateway[Authenticated gateways]
    Gateway --> Control[Resource node workflow governance]
    Gateway --> Engine[Query and node execution]
    Control --> Registry[Versioned registry and policy]
    Engine --> Broker[Authoritative scoped broker and budgets]
    Registry --> Broker
    Broker --> Read[Retrieval SQL code temporal adapters]
    Broker --> Connector[Constrained connector workers]
    Broker --> Model[Policy checked model gateway]
    Broker --> Sandbox[Isolated recursive worker]
    Sandbox --> Broker
    Read --> Evidence[Evidence validation and release checks]
    Connector --> Evidence
    Evidence --> Client
    Control --> Jobs[PostgreSQL leased jobs and checkpoints]
```

## Ownership and dependencies

| Module | Owns | Boundary |
|---|---|---|
| domain | Immutable request/result/evidence/scope records and public protocols | No framework, transport or storage imports |
| policy | Identity mapping, grant intersection, current revocation, roles and provider policy | One policy model reused at broker/backend checks |
| execution | Run acceptance, atomic reservations, dispatch, cancellation and bounded attempts | Models receive only scoped broker/model handles |
| resources | One source registry, connectors, mappings, lifecycle, sync publication and health | Node bindings reuse source IDs and sync state |
| context_nodes | Immutable packages, bindings, publication pointers and ephemeral compilation | No mutable global prompt or automatic policy promotion |
| workflows | DAG validation, explicit mappings, checkpoints and approval barriers | No hidden transcript handoff or arbitrary evaluation |
| evidence | Canonical IDs, provenance, freshness, claim linkage and disclosure | Current authorization checked before release |
| knowledge | Hybrid/exact retrieval, code references, normalized facts and optional temporal views | Derived indexes/graphs remain replaceable |
| memory | Explicit scoped retained data and compatibility/retention rules | Default writes disabled; no global write operation |
| adapters | Protocol/provider/parser/database/platform integrations | Upstream types stay private |
| api/mcp/sdk/cli/ui | Authentication and schema/transport translation | Invoke the same owning domain operations |
| evaluation | Fixed corpora, human labels, baselines and reproducible reports | Uses public interfaces and synthetic authorization fixtures |

The lead owns integration. Each implementation task receives non-overlapping ownership and a native Codex specialist. Development skills and agent frameworks never become runtime dependencies.

## Execution and data flow

Generic query acceptance derives identity, resolves only selected authorized sources, allocates a root budget, and applies deterministic routing. Exact lookup uses lexical/code search, aggregation uses approved SQL, bounded semantic lookup uses hybrid retrieval, history uses optional temporal interfaces, and complex evidence may use bounded tools or flagged RLM. A typed classifier may suggest a route but cannot expand source restrictions.

Node acceptance resolves an immutable version and current tenant binding in one transaction. The compiler builds a new envelope with trusted configuration and separately serialized untrusted input/evidence. Workflow acceptance validates a typed DAG and pins exact versions and mappings. Each node attempt has separate scratch and provider conversation state. Every operation reserves the common root budget and rechecks current authorization.

Ingestion stages immutable data under a constrained connector identity. Publication makes durable normalized data visible and advances the checkpoint atomically. ACL changes and tombstones enter the denying authorization path before cleanup. A crash or stale worker cannot publish using an expired lease fence. Evidence retains source-native identity, immutable version, locator and hash. Graph-derived claims link original evidence when available.

## Invariants

1. Authentication derives tenant/principal. Requests, models and node packages cannot supply effective authority.
2. Authority is the intersection of principal, tenant, resource ACL, node, workflow and runtime restrictions. Missing/stale policy denies access.
3. Pin configuration for reproducibility; reauthorize against current policy at dispatch, backend read, cache/memory use, handoff and display.
4. Generic engine configuration is immutable during execution. Publishing a node cannot change a generic route/evidence/envelope hash under deterministic fixtures.
5. Each node has an ephemeral envelope and private scratch/provider state. Evidence and predecessor results never become trusted instructions.
6. Root and child budget reservations are atomic. Parallelism, retries, schema repair and recursion cannot mint new allowances.
7. Human approval is a separate deterministic control-plane action. Model recommendations never approve exceptions or mutate production resources.
8. Every derived result retains contributing-source lineage. Revocation withholds transformed text as well as citations.
9. All tenant-owned relational references include tenant identity and use RLS plus explicit scoping. Non-owner runtime roles cannot bypass policy.
10. Frameworks, providers and retrieval engines implement replaceable contracts. No platform gets an authorization exemption.

## Adoption strategy

Import maintained libraries for transport/schema validation, database access, parsing, telemetry and bounded inference only after exact-version checks. Use HTTP adapters for independently deployed platforms. RAGFlow's observed Python constraint excludes direct import into a Python 3.12 core; separate service evaluation remains possible. DSPy is a candidate recursive reasoner, never the security boundary. LangGraph is a runtime alternative, not a default dependency. A simple PostgreSQL DAG must be compared against its durability/isolation costs before adoption. Graphiti remains optional and its reference servers cannot be treated as a production authorization layer.

The full evidence and adopt/import/extend/build/defer register is in [dependency research](docs/phase0/dependency-research.md). Licenses and advisories attach to exact artifacts, not names. Experimental hash locks are retained in [dependency evidence](docs/phase0/dependency-results/REPORT.md). An approved production lock and complete security qualification remain outstanding. [Platform evaluation](docs/phase0/platform-evaluation.md) defines the decisive experiment.

## Contracts and decisions

[Contract index](docs/contracts/README.md) links domain, connector, node, workflow, database and transport definitions. [ADR index](docs/adr/README.md) records scope reconciliation, architecture selection, authority, isolation, budgets, persistence, adoption and naming. [Threat model](docs/threat-model/README.md) maps concrete attacks to controls and required tests. [Traceability](docs/traceability/RTM.md) connects both numbered and prose requirements to acceptance cases and tasks.

## Approval conditions

Architecture approval accepts the proposed boundaries and contract direction. It does not approve production deployment, release, unknown licenses or unexecuted benchmark claims. Production implementation remains gated by required platform/dependency decisions. RLM enablement additionally requires sandbox and inherited scope/budget evidence. Owner decisions on production identity, residency, retention, distribution/license, workload and approval policy remain explicit gates.
