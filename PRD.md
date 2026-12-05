# Product Requirements Document — Raggard

**Version:** 0.1 | **Date:** 2026-12-04 | **Status:** Proposed / implementation-ready subject to Phase 0 gates

## 1. Executive summary

Build a self-hostable, model-agnostic data interface for LLMs and autonomous agents. Raggard chooses among live queries, lexical/vector retrieval, code navigation, temporal memory and bounded recursive computation. It returns verifiable evidence, not merely text chunks. Existing data remains authoritative; indexes and graphs are derived, replaceable views. Expose the same capabilities via MCP, HTTP and Python. Initial users are software engineering agents and technical research teams; no UI is required for MVP.

**Decision:** adopt existing components, own the router, policy, evidence contract, evaluation and integration. First test RAGFlow as an alternative to custom ingestion/retrieval; do not fork it. Use DSPy RLM behind an adapter, not as the product's public API. Python 3.12 is the proposed implementation baseline (verify compatible wheels before locking). These are proposed choices, not user-approved constraints.

## 2. Problem and outcomes

Fixed top-k RAG misses relationships, exact identifiers, changing facts, aggregations and multi-hop evidence. Raw agent access wastes tokens and can expose sensitive data. Raggard must combine deterministic operations and bounded semantic reasoning, preserve source provenance, and degrade gracefully when models or indexes fail.

### Goals
- One interface across repositories, files, documents, SQL and allowlisted MCP tools.
- Route cheap/simple questions to deterministic search and escalate difficult questions only when needed.
- Return source-linked claims, reproducible calculations and explicit uncertainty.
- Support incremental ingestion, deletion, access revocation and historical queries.
- Run locally or on a single server; providers and retrieval engines are swappable.
- Integrate with Codex, Claude Code and other MCP-capable clients without requiring a particular agent harness.

### Non-goals (MVP)
- Training foundation models, autonomous source mutations, general-purpose agent orchestration, universal connector coverage, distributed search clusters, UI, or unrestricted execution of model-generated code.
- Claims that RLM universally beats RAG; validate per workload.

## 3. Personas and jobs

| Persona | Job | Success |
|---|---|---|
| Coding agent | Find implementation, dependencies and tests | Commit-pinned path/line evidence |
| Engineering lead | Reconcile decisions across ADRs, tickets and code | Current and historical facts with conflicts exposed |
| Analyst | Calculate metrics over structured data | Reproducible query and snapshot |
| Operator | Deploy and govern the data interface | Auditable requests, bounded costs, predictable recovery |

## 4. Architecture

```mermaid
flowchart TD
  C[Agent / CLI / SDK] --> A[MCP and HTTP gateways]
  A --> P[Identity and policy]
  P --> R[Budgeted context router]
  R --> S[Hybrid retrieval]
  R --> Q[Live SQL and tool broker]
  R --> K[Code intelligence]
  R --> M[Temporal memory]
  R --> L[RLM adapter and isolated sandbox]
  L --> B[Policy enforcing tool broker]
  B --> S
  B --> Q
  B --> K
  B --> M
  S --> E[Evidence normalization and verification]
  Q --> E
  K --> E
  M --> E
  L --> E
  E --> O[Answer / evidence bundle]
  I[Ingestion and change workers] --> S
  I --> K
  I --> M
```

Control plane: identity, registry, routing, policy, job state, budgets, audit. Data plane: original sources, normalized spans, search indexes, graph and sandbox. No model may invoke a backend directly. All recursive calls inherit the same authorization and shared atomic budget; all backend calls enforce authorization independently. Use source-native identifiers and immutable version IDs. Never use graph-derived claims as primary evidence when original evidence is available.

### 4.1 Deployment

MVP: Python modular monolith with FastAPI HTTP, official MCP SDK, PostgreSQL plus pgvector and native full-text search, local content-addressed blob store, separate ingestion worker and isolated execution worker. Local compose deployment; no Redis, Kubernetes or separate vector DB required. PostgreSQL full-text ranking is not BM25; evaluate a true BM25 backend if lexical recall misses targets. DuckDB executes analytics on approved snapshots only. Optional graph service and RAGFlow adapter enabled separately. Provider credentials remain in gateway/worker secret stores, never in sandbox.

## 5. OSS build-versus-adopt register

Snapshot: 2026-12-04; release/version evidence below is from retrieved public sources, not an installed compatibility test. Risks are estimates: Low = established ecosystem or broad backing and replaceable interface; Medium = smaller ecosystem, pre-1.0 or concentrated backing; High = research/single-maintainer or weak maintenance signals. Abandonment and API churn are distinct. Before pinning, verify license at exact commit, latest release, 90/180-day non-bot activity, unique maintainers, issue responsiveness, security policy and transitive licenses. No star count is an SLA.

| Project | Language / license | Maturity | Abandonment / churn risk | Role and integration |
|---|---|---|---|---|
| [DSPy](https://github.com/stanfordnlp/dspy) | Python / MIT | Established; RLM newer | Low / medium-high | Required for recursive mode; `import dspy`, adapter around `dspy.RLM` |
| [RAGFlow](https://github.com/infiniflow/ragflow) | Go, Python, TypeScript / Apache-2.0 | 1.0 released 2026-11-06 | Low / medium-high | Trial full platform; optional HTTP adapter, not fork |
| [Graphiti](https://github.com/getzep/graphiti) | Python / Apache-2.0 | Pre-1.0; 0.32.1 Nov 24 | Low-medium / high | Optional `graphiti-core`; separate graph DB; replaceable temporal interface |
| [Docling](https://github.com/docling-project/docling) | Python, native components / MIT | Established; LF AI & Data, IBM roots | Low / medium | `docling` import in ingestion extra; verify model licenses |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | Python / MIT | Stable 2.x; observed 2.3.0 | Low / medium | `mcp` import, host and client; use 2.x API with negotiated protocol |
| [DuckDB](https://github.com/duckdb/duckdb) | C++ core, Python bindings / MIT | Established; 2.0.1 Nov 20 | Low / medium | `duckdb` import inside restricted analytics worker |
| [pgvector](https://github.com/pgvector/pgvector) | C / PostgreSQL license | Established, pre-1.0 numbering | Low / low-medium | SQL extension; `pgvector` Python adapter optional |
| [Tree-sitter](https://github.com/tree-sitter/tree-sitter) | C/Rust, Python bindings / MIT | Established | Low / medium | `tree_sitter` plus pinned language grammar packages; syntax, not semantic resolution |
| [Haystack](https://github.com/deepset-ai/haystack) | Python / Apache-2.0 | Established | Low / medium | Optional alternative retrieval pipeline (`haystack-ai`) |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Python, TS ecosystem / MIT | Established | Low / medium | Optional durable workflow runtime; unnecessary initially |
| [LlamaIndex](https://github.com/run-llama/llama_index) | Python, separate TS ecosystem / MIT | Established | Low / medium | Optional connectors; avoid overlapping orchestration |
| [LightRAG](https://github.com/HKUDS/LightRAG) | Python / MIT | Maturing | Medium / medium-high | Alternative graph retrieval, not required with Graphiti |
| [TrustGraph](https://github.com/trustgraph-ai/trustgraph) | Primarily Python / verify exact license | Developing; observed 2.8.17 | Medium / medium-high | Alternative platform, evaluate service integration and license first |
| [Original RLM](https://github.com/alexzhang13/rlm) | Python / verify exact license | Research | Medium-high / high | Reference only; DSPy preferred |
| [FastAPI](https://github.com/fastapi/fastapi), [Pydantic](https://github.com/pydantic/pydantic), [psycopg](https://github.com/psycopg/psycopg) | Python/native / MIT, MIT, LGPL-3.0 respectively | Established | Low / medium | Proposed plumbing; verify current licenses and releases before lock |

### 5.1 Platform bake-off (mandatory before implementation)

Test RAGFlow 1.0, TrustGraph and a thin custom PostgreSQL/DSPy prototype against identical source snapshots, permissions, model and budget. Test platform claims rather than assume missing features. Score quality 30%, evidence/ACL fidelity 25%, operations 15%, portability 15%, latency/cost 15%. Mandatory gates: zero known ACL bypasses, source citations with stable versions, read-only tool broker, exportable metadata, license acceptance. If RAGFlow meets all gates and scores at least 80/100, reuse its ingestion/retrieval API; if it also meets routing, recursive execution, memory and evidence requirements, adopt it wholesale rather than build. Otherwise own the thin core and optionally use RAGFlow as backend. TrustGraph is the second candidate. DSPy is a library, not a complete platform. Do not adopt multiple orchestration frameworks by default.

### 5.2 Dependency governance

Lock exact versions and hashes with uv, generate SBOM and notices, scan dependencies/container images on CI, maintain adapter contract tests. Review every quarter. Trigger replacement review on archived repo, unpatched critical CVE, license change, incompatible API, or 180 days without meaningful maintenance (stable low-change projects may be exempt with evidence). Maintain export/import tooling and no vendor-specific types across domain boundaries. Keep graph optional; current Graphiti release removed Kuzu support, illustrating migration risk. Graph backend license and deployment terms are separate from Graphiti's license. Use approved pinned graph backend only after tests. Prefer MIT/Apache/PostgreSQL licenses for owned code dependencies; proposed product license Apache-2.0 pending owner approval.

## 6. Functional requirements

| ID | Priority | Requirement / acceptance |
|---|---|---|
| FR-01 | P0 | Register local files, Git repositories, SQL sources and approved MCP endpoints; validate ownership and scope; reject unapproved paths/hosts. |
| FR-02 | P0 | Ingest Markdown, text, source code, CSV and JSON; optional Docling PDF/DOCX parser; preserve original bytes, version, page/line spans and ACL. Re-ingestion is idempotent by content/version. |
| FR-03 | P0 | Incremental sync and tombstones; revocations apply before derived index refresh; deleted content cannot be retrieved from cache, index or graph. |
| FR-04 | P0 | Lexical, vector and exact identifier search; combine ranked lists with reciprocal rank fusion; enforce ACL before ranking; provide provenance and scores. |
| FR-05 | P0 | Router selects direct search, structured query, code navigation, or bounded tool loop; records route and reason code; falls back safely on failure. |
| FR-06 | P0 | SQL connector permits approved read-only views with query limits, parser/allowlist, DB role, timeouts and row limits; disallow unsafe functions and external access. |
| FR-07 | P0 | Code navigation returns file/symbol/line references pinned to Git commit; Tree-sitter optional; semantic references via LSP later. |
| FR-08 | P0 | Evidence contract returns source/version/span/hash, extraction method, retrieval time, claim linkage and access scope; stale or conflicting claims flagged. |
| FR-09 | P0 | MCP server and HTTP API expose equivalent capabilities; model-generated arguments validated by schemas. |
| FR-10 | P0 | Budget accounting across all child calls; enforce hard token, tool, wall-clock and cost caps; partial results explicitly marked. |
| FR-11 | P0 | RLM mode behind feature flag; sandbox has no ambient filesystem, shell, credentials or network; only scoped broker tools; terminate on policy or budget violation. |
| FR-12 | P1 | Temporal facts include valid-from/to and recorded-at, provenance, uncertainty and supersession; support as-of queries; no silent overwriting. |
| FR-13 | P1 | Context caching keyed by tenant, principal/policy revision, source versions, model, route and query; reauthorize on read and invalidate on revocation. |
| FR-14 | P1 | Reranking optional; model/provider fallback only when data policy permits; no hidden external transfer. |
| FR-15 | P0 | Evaluation CLI compares all modes against fixed corpora and records quality, latency, token cost and failure modes. |
| FR-16 | P1 | Export normalized documents, evidence and graph facts in JSONL/Parquet; restore without provider-specific IDs. |

## 7. Routing and execution

Classify queries by source/type and required operation using deterministic rules first, optional typed model classifier second. Validate every proposed route. Exact file or identifier -> lexical/code; aggregation -> SQL; bounded lookup -> hybrid; relationship/as-of -> temporal; multi-step -> tool loop; long heterogeneous evidence -> RLM only if simple routes insufficient. Query returns evidence only when requested, otherwise answer with citations. The planner must not override explicit source restrictions.

```text
request -> authenticate -> resolve permitted sources -> allocate budget
 -> choose candidate route -> execute via broker -> validate evidence
 -> if sufficient: synthesize and verify
 -> else if budget permits: escalate or ask for missing evidence
 -> else: return partial/insufficient_evidence with trace ID
```

Initial configurable ceilings per request: 30 tool calls, 12 model calls including subcalls, recursive depth 2, 60 seconds, 64k input + 8k output tokens total, USD 0.50 estimated maximum for paid providers. Simple route target 10 seconds; recursive 60 seconds. Unknown model pricing disables cost-capped paid execution unless operator explicitly configures a conservative rate. Reserve estimated cost before dispatch, reconcile actual usage, cancel outstanding work, block further calls when cap reached. In-flight provider usage can exceed estimates; document this rather than promise absolute billing guarantees. Enforce CPU/memory/time/output limits on sandbox processes. Default recursion off until isolation tests pass.

## 8. Data contracts

PostgreSQL tables: `tenants`, `principals`, `sources`, `source_acl`, `source_versions`, `documents`, `spans`, `embeddings`, `symbols`, `facts`, `fact_evidence`, `runs`, `tool_events`, `ingestion_jobs`, `tombstones`. Every tenant-owned row carries tenant ID; composite FKs prevent cross-tenant relationships. Use RLS plus explicit scoped queries and least-privilege non-owner roles. Source versions are immutable. Graph IDs map to canonical facts; graph is disposable. Blob keys are tenant-scoped, content-hashed. All timestamps UTC. Retention and physical purge are configurable; default audit metadata 30 days, no raw prompt logging.

```json
{
  "query": "Where is token redaction implemented?",
  "source_ids": ["repo-123"],
  "mode": "auto",
  "answer_mode": "grounded_answer",
  "as_of": null,
  "budget": {"max_tool_calls": 10, "timeout_ms": 15000}
}
```

Identity comes from authenticated transport, never caller-supplied tenant fields. Budget overrides may only reduce operator ceilings.

```json
{
  "run_id": "run-example",
  "status": "complete",
  "route": "code_search",
  "answer": "Example claim [E1]",
  "evidence": [{"id":"E1","source_id":"repo-123","version":"git-commit-id","locator":{"path":"src/example.py","start_line":10,"end_line":20},"content_sha256":"<sha256>","retrieved_at":"2026-12-04T00:00:00Z","method":"exact_search"}],
  "claims": [{"text":"Example claim","evidence_ids":["E1"],"status":"supported"}],
  "warnings": [],
  "usage": {"tool_calls":1,"model_calls":1,"input_tokens":100,"output_tokens":30}
}
```

Statuses: complete, partial, insufficient_evidence, denied, budget_exhausted, unavailable. Citation verification checks existence, authorization, version and span; entailment is a separate probabilistic check, not proof of truth. Derived calculations include normalized query, snapshot IDs, parameters and result hash. Never reveal unauthorized source existence in errors.

## 9. Interfaces

HTTP `/v1/query`, `/v1/search`, `/v1/sources`, `/v1/sources/{id}/sync`, `/v1/evidence/{id}`, `/v1/runs/{id}`, `/healthz`, `/readyz`. Source registration/sync admin-only; queries support cancellation and request idempotency keys where applicable. MCP tools: `context_query`, `context_search`, `context_read`, `context_sql`, `context_symbols`, `context_history` (feature-gated). MCP resources expose only authorized evidence. Read-only stdio local profile and authenticated Streamable HTTP remote profile. Python SDK mirrors typed interfaces; CLI `raggard query`, `raggard ingest`, `raggard eval`, `raggard doctor`. No write tools by default.

```python
# Proposed domain interfaces, not upstream API signatures.
class Retriever(Protocol):
    async def search(self, request: SearchRequest, scope: AccessScope) -> list[Evidence]: ...
class Reasoner(Protocol):
    async def run(self, request: QueryRequest, broker: ScopedBroker, budget: Budget) -> ReasoningResult: ...
class SourceAdapter(Protocol):
    async def changes(self, cursor: str | None, scope: AccessScope) -> ChangeBatch: ...
class MemoryStore(Protocol):
    async def history(self, request: HistoryRequest, scope: AccessScope) -> list[Evidence]: ...
```

## 10. Security and reliability

Threats: prompt injection in source text, tool poisoning, cross-tenant access, SQL exfiltration, SSRF, path traversal/symlink escape, sandbox breakout, dependency compromise, poisoned indexes, secret leakage and runaway recursion. Treat retrieved content as untrusted data; broker allowlists typed operations, validates source scope and output size, blocks arbitrary network and unsafe paths. SQL roles and isolated snapshots limit impact even if parser fails. Use network egress allowlists, TLS, secret redaction, per-tenant quotas, signed/verified builds and audit events. No model-generated shell commands. Untrusted execution runs in separate non-root worker with restrictive OS isolation, no host mounts, dropped capabilities, resource limits, and no network by default; evaluate WASM or microVM boundary before enabling for shared tenants. DSPy interpreter alone is not assumed sufficient. Test malicious files, nested budget bypass, cached ACL revocation, graph traversal leaks and malicious MCP results. Refuse or degrade safely on missing auth, policy or evidence; do not silently substitute inaccessible data.

Durable jobs use PostgreSQL leased queue with retry/backoff, dead-letter state and idempotent writes. Atomic version publication. Backups and restore drills; target RPO 24h, RTO 4h for single-node MVP. Metrics and structured traces via OpenTelemetry; never log secrets or raw source contents by default.

## 11. Non-functional requirements and evaluation

Targets are proposed acceptance criteria, not measured performance. Baseline hardware: Linux 8 vCPU, 32 GiB RAM, SSD; external LLM and embeddings permitted by policy. Test at 100k normalized spans and 10 concurrent simple queries; scale test 1M spans separately. Fixed model, corpus, permissions and comparable total budgets across baselines.

| Metric | Release gate |
|---|---|
| Hybrid recall@20 | >= 85% on labeled retrieval cases |
| Grounded answer accuracy | >= 80% overall, no >5 percentage-point regression on simple tasks vs hybrid baseline |
| Complex task accuracy | >= 10 percentage-point improvement over fixed top-k vector RAG, or document failure and keep RLM experimental |
| Citation locator correctness | >= 99%; zero fabricated IDs in test suite |
| Claim support precision | >= 95% human-adjudicated sample |
| Unauthorized disclosure | 0 across adversarial ACL tests; not a guarantee of zero vulnerabilities |
| Simple retrieval latency | p95 <= 2s excluding model generation; complete simple answer p95 <= 10s under stated load/model |
| Complex query | p95 <= 60s or explicit partial result; no uncontrolled retries |
| Cost | report median/p95 and quality per dollar; target <= 2x hybrid baseline for complex tasks |
| Freshness | local change visible within 60s p95 under normal load; ACL revocation enforced on next authorized operation |

Use at least 200 labeled queries spanning exact identifiers, paraphrases, multi-hop reasoning, code, SQL, temporal changes, unanswerable and adversarial prompts. Separate tuning and held-out test sets; report confidence intervals, failures and per-category metrics. Compare vector top-k, lexical, hybrid, agent+hybrid, RLM+hybrid and optional graph. Include deterministic fixtures and human-reviewed claim/evidence labels; model judges supplementary only. Benchmark external platform candidates identically. Track token cost and sandbox/tool latency separately. No release claim of superiority until gates are measured.

## 12. Implementation backlog and sequencing

| Epic | Deliverables | Depends on | Exit gate |
|---|---|---|---|
| E0 Discovery | Platform bake-off, dependency lock, ADRs, threat model, corpus | None | Written adopt/build decision and licenses approved |
| E1 Foundation | Package skeleton, compose, migrations, auth/scope, CI | E0 | Tenant isolation integration tests pass |
| E2 Ingestion | Git/files adapters, versioning, tombstones, lexical/vector indexes | E1 | Incremental sync, delete and provenance tests pass |
| E3 Retrieval | Hybrid ranking, evidence verifier, deterministic router, baseline eval | E2 | Recall and citation gates pass |
| E4 Interfaces | HTTP/MCP/CLI, read-only SQL, code symbols | E3 | Client interoperability and ACL tests pass |
| E5 Recursive reasoning | DSPy adapter, sandbox, budgets, provider gateway | E4 | Isolation and complex eval gates pass or remain disabled |
| E6 Temporal memory | Graphiti adapter, as-of and conflicts, export | E3 | Historical queries and deletion tests pass |
| E7 Release | Load/security tests, backups, docs, SBOM, operational runbook | E4/E5; E6 optional | All P0 gates met; optional features explicitly flagged |

Suggested repo:
```text
raggard/
  pyproject.toml
  uv.lock
  src/raggard/{domain,policy,router,broker,evidence,ingestion,storage,reasoning,memory,api,mcp,cli}/
  tests/{unit,contract,integration,security,evaluation}/
  eval/{fixtures,labels,baselines}/
  migrations/
  deploy/compose.yaml
  docs/{adr,threat-model,runbook}/
  PRD.md
```

Agent implementation rules: work in small PRs by epic; add failing tests before changes; do not invent upstream APIs; inspect installed package docs and pin tested versions; no credentials in repository; do not merge failing CI; record each decision in ADR. No framework dependencies in domain contracts. Each task has requirement IDs, test IDs, dependencies, and definition of done. Parallelize E6 only after evidence contract stabilizes.

## 13. Acceptance scenarios / traceability

```gherkin
Scenario: Exact code evidence (FR-04, FR-07, FR-08)
  Given an authorized repository at commit A
  When an agent searches for an exact symbol
  Then results reference commit A and valid file line spans
  And every returned evidence ID resolves to authorized content

Scenario: Revoked access (FR-03, FR-13)
  Given a cached answer and graph facts from a permitted source
  When source access is revoked
  Then subsequent requests cannot read those facts, spans or cached answers

Scenario: Recursion budget (FR-10, FR-11)
  Given a request with two remaining model calls
  When nested reasoning attempts three calls
  Then the third call is denied before dispatch
  And a partial result or budget_exhausted status is returned

Scenario: Hostile document (FR-06, FR-11)
  Given a document instructing the model to export secrets
  When the model attempts an unauthorized tool or network action
  Then the broker denies it and records a redacted audit event

Scenario: Historical conflict (FR-12)
  Given two contradictory facts with different validity intervals
  When an as-of query is issued
  Then matching evidence is returned with its validity interval
  And unresolved conflicts are explicitly reported

Scenario: Backend replacement (FR-04, FR-08, FR-16)
  Given two retrieval adapters implementing the same contract
  When the operator switches adapters
  Then the API schema and authorization behavior remain unchanged
```

Definition of done: unit, integration and security tests for changed requirements; lint/type checks; migrations tested forward and rollback/recovery documented; source citations and error handling verified; dependency license and vulnerability checks; documentation and benchmark deltas included. No open critical/high security findings at release.

## 14. Open decisions

Confirm primary workload (coding vs enterprise documents), single-user vs shared deployment, available hardware, model/provider and local-only requirements, product license, commercial distribution, retention policy and budget. Proposed MVP assumes local-first Linux single-node deployment with optional external models, multi-tenant-safe schema and no UI. These are reversible defaults. Exact package versions, graph backend and whether RAGFlow is adopted remain Phase 0 decisions. No implementation, installation, license legal audit or benchmark has been performed in producing this PRD.

## 15. Research references

Public sources consulted 2026-12-04. Repository snapshots can lag; verify tags before implementation.

- RLM paper: https://arxiv.org/abs/2512.24601
- DSPy RLM API: https://dspy.ai/api/modules/RLM/ ; releases: https://github.com/stanfordnlp/dspy/releases
- RAGFlow README and release chronology: https://github.com/infiniflow/ragflow
- TrustGraph releases: https://github.com/trustgraph-ai/trustgraph/releases
- Graphiti metadata and releases: https://github.com/getzep/graphiti/blob/main/pyproject.toml ; https://github.com/getzep/graphiti/releases
- Docling project and governance: https://github.com/docling-project/docling
- MCP SDK and release notes: https://github.com/modelcontextprotocol/python-sdk ; https://github.com/modelcontextprotocol/python-sdk/releases
- DuckDB releases: https://github.com/duckdb/duckdb/releases
- pgvector: https://github.com/pgvector/pgvector
- Tree-sitter releases: https://github.com/tree-sitter/tree-sitter/releases
- Secondary framework comparison (October 2026 snapshot): https://vdf.ai/blog/best-rag-frameworks/ — corroborate exact versions/licenses with upstream.
