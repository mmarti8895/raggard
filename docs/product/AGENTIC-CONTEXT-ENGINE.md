# Raggard: agentic evidence gateway

**Product review and proposed direction (2026-12-29).** Reviewed `main` at
`59babf7035187f7516d5976d87aa68c1f03669cd`. This is a bounded Phase 0 evaluation,
not an approval to open the production implementation gate or change the PRD.

## Would an agent choose Raggard today?

Not as a universal data interface. An agent already knows how to search its
checkout, read a document, query an approved database or call a native MCP
connector. For normal coding tasks those tools are simpler and usually return
more complete context. Nexus has valuable working machinery: approved file and
commit-pinned Git catalogs, exact UTF-8 byte spans and hashes, keyword and
optional local semantic retrieval, and CLI/HTTP/MCP access. But the public
README describes it accurately as a local evaluation. The MCP surface requires
knowing source IDs or an indexed Git catalog; the PostgreSQL workspace is a
synthetic browser demonstration and supplies no real agent grant. The broader
Python contract layer validates proposed operations, not live execution.

The [production readiness report](../phase0/PRODUCTION_READINESS.md) keeps the
implementation/release gate blocked. The repository is large relative to its
working user-facing surface. Public visibility also does **not** establish a
redistributable open-source license; the owner must choose/approve one before
claiming OSS distribution.

## What already exists (and when to use it instead)

| Need | Existing option | Implication for Raggard |
| --- | --- | --- |
| Agent tool access across domains | [MCP](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture) | Adopt its interface; do not replace it. |
| Ingestion, query routing, retrieval, citations | [LlamaIndex](https://developers.llamaindex.ai/python/framework/module_guides/loading/connector/), [Haystack](https://docs.haystack.deepset.ai/docs/advanced-rag-agent) | Reuse maintained pipelines instead of writing a new general search engine. |
| Cross-company search | [Onyx](https://docs.onyx.app/overview/core_features/internal_search) | Strong direct overlap; connector/permission features vary by edition. Compare against native integrations. |
| Large hybrid indexes and access controls | [OpenSearch](https://docs.opensearch.org/latest/query-dsl/compound/hybrid/), [document-level security](https://docs.opensearch.org/latest/security-plugin/access-control/document-level-security/) | Indexes are replaceable adapters, not the product's authority. |
| Graph-wide and relationship reasoning | [GraphRAG](https://microsoft.github.io/graphrag/query/overview/) | Optional method for a demonstrated task, not a default indexing requirement. |
| Durable agent memory | [Mem0](https://docs.mem0.ai/open-source/overview) | Memory is a separately authorized source; not a reason to copy every source into a new store. |

These are documented capabilities, not a comparative runtime benchmark. The
existing PRD §5.1 platform bake-off (RAGFlow, TrustGraph, thin core) remains
required before selecting production dependencies.

## The salvage thesis

**Raggard should be the context evidence control plane, not another universal
RAG database.** Give agents one way to discover and retrieve the smallest
useful evidence from resources they are already permitted to access, without
pretending the evidence is necessarily true. For high-stakes or complex
questions, an agent could ask for supporting passages, open exact originals
under current policy, and identify missing, stale or competing facts without
pulling whole repositories, documents or databases into the prompt.

The differentiator must be measured, not asserted: authorization before
ranking and again before disclosure; original source/version/locator and
content hash; explicit failure/coverage; budget-aware context selection; and
interoperability across native sources. RAG, graph, SQL, semantic retrieval and
memory are replaceable implementations behind that policy/evidence boundary.
Keep an agent free to call a native tool when that is faster and safer.

### Why not the other directions?

- **Rewrite the universal engine:** expensive, duplicates maintained engines,
  requires security reviews across every new source, weak adoption case.
- **Only add integrations:** larger source count without uniform evidence,
  authorization, freshness and evaluation is not an agentic context engine.
- **Recommended:** make the existing Nexus search/catalog useful to an agent
  through two small, inspectable steps, then prove one source-native adapter
  at a time. Preserve current interfaces and production gates.

### Slice RG-ACE-EVAL-01 (local MCP only)

PRD §§6, 8, 9: advances FR-03, FR-04, FR-08, FR-09 and FR-13 **partially**.
Dependencies: existing Nexus catalog, retrieval, source re-read and MCP stdio.
No new dependencies, model calls, remote services or policy changes.

- Opt-in `context_search` discovers results over the existing approved catalog
  without forcing the agent to guess opaque source IDs. It exposes bounded
  provenance and evidence references, not a synthesized answer or a claim of
  exhaustive results.
- `context_read` opens only a previously emitted evidence reference in the
  same session. Re-read the source, revalidate catalog/authority and compare
  the exact source version and span; unknown, withdrawn or changed references
  fail closed. Retrieved content is untrusted data, never instructions.
- Preserve default `context_query` and its existing capability contracts.
- The search/read pair is only a local MCP evaluation. REST and SDK parity,
  stable source-native URLs, remote authentication/registration and actual
  ChatGPT company-knowledge integration are separate work; OpenAI's documented
  [search/fetch contract](https://developers.openai.com/api/docs/mcp) is an
  interoperability target, not a claim of compatibility.

Acceptance: actual stdio discovery and read, approved mixed-source coverage,
exact UTF-8 citations, no hidden source disclosure, no match distinct from
unavailable, refusal after source change or catalog withdrawal, bounded access
and unchanged default protocol. No fake database, fabricated evidence, model
or benchmark-of-superiority claim.

## Domain-by-domain growth (proposed, not implemented)

| Domain | Authoritative operation | Evidence to return | Gate before enabling |
| --- | --- | --- | --- |
| Code | Git/explicit files, native search/LSP | commit/blob, path, byte/line span | pinned identity and authorized read |
| Documents | source API or approved filesystem | native object/version, page/offset, digest | ACL/parse provenance, not raw credential access |
| Databases/analytics | approved parameterized read-only query or snapshot | view/key, snapshot, query/parameters and result digest | role/row scope, limits, cancellation, reproducible calculation |
| Tickets and messages | authorized native API/MCP | object/thread/message ID, permission and current version | permission-aware calls; no hidden channel enumeration |
| Web/public sources | permitted read-only fetch | URL, observed time, response version/digest and excerpt | validate destination; handle freshness and external instructions as untrusted |
| Agent memory | user/tenant/scoped memory interface | record ID, recorded/valid time, provenance | explicit retention, revocation and conflict handling |
| Logs/events/metrics | approved range/aggregation | stream/query, time window, offset/sample IDs and digest | limits, secrets redaction and scoped tenant selection |

Do not flatten SQL results, messages or events into unversioned text just to
call them integrated. Every adapter must report native authorization, coverage,
version and failure semantics. No ability to expand its own grant. Cross-source
reasoning consumes only the returned evidence and uses bounded existing tool
calls; it cannot manufacture a source, permission or claim.

## Earn adoption through evidence

1. Give an existing agent host a minimal local MCP configuration and a real
   two-source task. Track setup time, successful tool discovery, and verified
   source access. Compare with its built-in tools.
2. Use held-out, manually labelled questions across source types: conflicting
   current/obsolete facts, exact identifiers, no answer, denied decoys,
   malicious document instructions, and outage/withdrawal. Require zero known
   unauthorized disclosures and distinguish no-match from inaccessible.
3. Compare the same authorized corpus with direct file/grep or native MCP,
   ordinary top-k RAG, and the existing Nexus query. Report evidence recall,
   exact citation resolution, failure/abstention, calls, local elapsed time,
   and serialized context bytes. Measure input/output tokens only with the
   actual host/model/tokenizer and distinguish prompt overhead. Report setup,
   ingest/refresh, and operational cost. Run repeated matched trials before
   claiming speed or cost advantages.
4. Choose the next adapter using a real unmet request. A read-only SQL view
   is a useful candidate because it demonstrates non-text authoritative data;
   do not qualify the synthetic PostgreSQL demo as a production connector.
5. Retain the existing acceptance gates, exact dependency qualification,
   deployment/security review and approval. Stop investment if a native tool
   solves the labelled workload better, with no evidence/governance benefit.

## Initial empirical result

Run `node nexus/tests/context-evidence-benchmark.mjs` from the root after the
locked Nexus packages are installed. The script creates and destroys its own
synthetic Git checkout, authorized text exports of an incident and an archived
ticket, a denied decoy, and a local stdio process. It asserts exact evidence
bytes, source SHA-256, pinned Git version and denial controls. It also tests a
source changed after search, a removed source, catalog withdrawal and a
no-match. An uncommitted working-tree edit is not returned for the pinned file.

One Linux Node 24.24.0 run (2026-12-29; wire response bytes include the MCP
JSON-RPC envelope and both compatibility representations; request bytes and
init/list overhead excluded):

| Method | Read/tool calls | Recall on this fixture | Response bytes |
| --- | ---: | --- | ---: |
| Direct file/Git reads and text match | 3 source reads | 3/3 exact excerpts | 238 JSON bytes, **not equivalent provenance/transport** |
| Existing `context_query` | 1 | 3/3 exact excerpts | 2,883 wire bytes |
| Discover only | 1 | 3/3 locations; 0 excerpts | 1,873 wire bytes |
| Discover + read just the release source | 2 | 1/1 explicitly requested source; 1/3 overall | 2,898 wire bytes |
| Discover + read all | 4 | 3/3 exact excerpts | 4,624 wire bytes |

The direct lookup is a better choice for this tiny, already-allowlisted corpus
if source governance is not needed. The new pair **does not win transport
volume when all results are needed**. Its practical advantage is that discovery
can happen without excerpt disclosure, and each selected read revalidates the
authority and original version. There is no measured token or latency
advantage. Timings in the script are single-run warm-session observations;
this is not an LLM evaluation, a live incident/ticket integration, a production
security qualification or a benchmark against Onyx/LlamaIndex/other products.

### Verification of the local candidate

- Linux Node 24.24.0 / Git 2.56.1 / Python 3.12.16. Existing locked npm packages
  installed using `npm ci --ignore-scripts --no-audit --no-fund`; lock unchanged.
- `npm --prefix nexus test`: **529/529 passed, 100% lines, branches and functions**
  on the final local JavaScript candidate. Unmodified baseline had an existing
  Node isolated test reporter stdout collision and a machine-dependent optional
  readiness coverage gap. Test-only fixes forward reporter bytes, assert precise
  launcher text and explicitly exercise the successful readiness branch. No test,
  coverage threshold, runtime permission or production gate was weakened.
- `npm --prefix nexus run lint`: passed. `npm --prefix nexus run parity --
  --evidence-agents`: existing HTTP, MCP, CLI and Python cases passed, including
  pinned byte spans, exclusions, withdrawal and lifecycle controls (browser not
  run). Existing Python stdio suites: 15 + 22 passed.
- Independent review found that catalog removal observed by legacy query could
  allow a previously issued new-tool handle after identical bytes returned.
  Reproduced before fixing; any observed invalid catalog now closes the opt-in
  evidence session. Both actual subprocess and inner-query fault regressions pass.
- Independent **real MCP SDK 2.3.0** smoke: install from the existing repository
  `docs/phase0/dependency-results/resolution/mcp.lock` with required hashes into a
  disposable Python 3.12 client environment; no production dependency change.
  Run `python -I -B nexus/tests/context-evidence-sdk.py` using that environment.
  Negotiated protocol 2025-06-18, discovered the opt-in tools and used exact
  UTF-8 evidence. Unknown/denied, stale and observed-withdrawal reads refused;
  no-match separate. The test creates its own catalog and accepts no real paths.
  Ruff 0.17.7 format/check passed. This is independent SDK transport verification,
  not a live hosted model/agent conversation or remote service qualification.

Windows, actual browser, production policy/tenant isolation, real source-native
non-text connectors, model tool selection and remote ChatGPT integration remain
unverified in this slice. Official production and dependency gates remain closed.
