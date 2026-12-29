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


### Actual source and schema follow-up

A real public-repository pilot used four expressly selected files at PR #29
commit `ad6a02efb54aaf58b6aacd570f22092cb19ecc07`: PRD.md,
`nexus/agents/query.mjs`, `nexus/agents/mcp.mjs`, and `nexus/stdio.mjs`.
The unindexed whole selection correctly refused the existing 1,000-passage
ceiling. The reviewed indexed selection built four entries, zero skips.
`context_search` over indexed scope for `RAGGARD_AGENT_EVIDENCE` returned
one relevant and two broad-keyword matches. Narrowing with its identified
source ID and backtick exact identifier `RAGGARD_AGENT_EVIDENCE` returned one
match at `nexus/stdio.mjs:24`, bytes [432,474), verified against raw Git blob
SHA-256 `499aef3c048f8118ae1ca0739ca5b1b90400e6096f606fd0254ed26b97f83622`.
Native exact grep still wins direct identifier lookup; this is a concrete
retrieval limitation, not a reason to silently weaken index limits.

The two optional MCP tools now declare strict structured output schemas
(legacy query unchanged). Actual MCP SDK 2.3.0 validated hit/read/empty results,
including real pinned indexed Git and explicit exact-identifier results;
negative schema controls rejected stray answer text, falsely exhaustive
coverage, inconsistent no-match, invalid digest and offset. The full Nexus
suite again passed 529/529 with 100% line/branch/function coverage, and
independent code review found no concrete mismatch. The schemas check result
shape; they do not replace authorization or independently validate claims.


### Actual local model and Windows acceptance on PR #29's first head

Windows tests used a fresh checkout of exact commit
`ad6a02efb54aaf58b6aacd570f22092cb19ecc07` (tree
`7b08b3ea18235e04c81fa5aedd4c0c0ffe409c11`), Node 24.14.0 and the existing
locked npm packages. Seven of eight targeted tests passed; the indexed test
was blocked creating its catalog by a sandbox hard-link `EPERM`. A separate
same-directory synthetic `fs.linkSync` control independently reproduced
`EPERM`. No bypass or weaker grant semantics were used. The Windows transport
benchmark passed three exact evidence sources and all denial controls,
including mixed pinned Git/local-file reads. Full Windows and real browser
qualification remain open.

**Actual agent acceptance (not a mock or an LLM self-grade).** With owner
authorization and independently checked physical memory, a local Strata
`qwen3.6-35b-a3b-ud-q4_k_xl` used the real MCP-derived function schemas and
synthetic approved notes. It selected native `context_search`, then
`context_read` with the issued handle. The first complete trial retrieved the
correct incident and matching SHA/UTF-8 span but failed strict final raw JSON
because it returned a Markdown fence; final fact/ID were not asserted. The
next, bounded trial required native tool selection and retained the final
response. It **passed** factual grounding and strict raw JSON independently:

| Actual local trial | Observed result |
| --- | --- |
| Native tool sequence | `context_search` → `context_read` → final answer |
| Retrieved source | `incident_record`, “Orchid service recovered at 15:00 UTC.” |
| Exact source SHA-256 and byte span | `10da0887ff54ee95e138c9398568271e1662ecbeefd2906d2ad3e3caa8d0c6be`, [0,38) |
| Exact evidence handle | `b8ec36a1f9430282927e16dbe6fe637ca38c49afd0acad11c9d5d06c9b119e4c` |
| Raw final | Correct 15:00 UTC fact and the same handle; no fence normalization |
| Local usage | 3 calls; 2,182 reported prompt / 193 completion tokens (includes caching, not billing) |
| Local time/headroom | 6.171s total completion-call time; 11,063 to 11,058 MiB available before/after |

The independent check parsed the actual retained raw answer, matched the
selected/read/returned handle, calculated the excerpt SHA-256 and byte length,
and verified the recorded fact. Original v3 harness SHA-256
`5c7c7edd3791901c46b437ce80423bb071ce9798eb653960623ff2316c8b7db9`, receipt
SHA-256 `79e7b92f8d2d777d3b70e893effb63bcd17e0f7fdea2a41a92034ad0563cf819`.
The now-reusable `nexus/tests/context-evidence-qwen.mjs` adapts that harness
with explicit opt-in, model preflight, source commit/tree reporting, response
bounds and direct loopback-only HTTP. Its guard and live MCP integration were
independently exercised against a scripted **fake** local model, including
rejection of a forged handle; this adapted harness has not yet been rerun with
real inference. The actual Qwen receipt above is tied to the earlier exact
candidate, not every subsequent change. No private source or actual incident
records were used; no paid model fallback or service change.

This proves a real local model can use the two tools and cite the exact selected
source. It does not establish that every model, query, data domain, production
host or remote ChatGPT product will work. A held-out real source/domain study
and authorization-qualified upstream adapter remain next milestones.

### Distinct real public-code agent task

The same local model, on separately approved exact public PR #29 first head,
received a new question without the answer or evidence ID: which environment
variable and value enable the optional evidence tools? Its disposable catalog
contained two approved commit-pinned implementation/contract files, with
source labels available to the model. It selected native `context_search`
with a natural-language query and explicitly selected `host_entrypoint`,
then selected the first issued `context_read` handle. The host returned an
actual implementation passage at `nexus/stdio.mjs:24` (bytes [432,474)):
`process.env.RAGGARD_AGENT_EVIDENCE === "1"`. The independent raw Git SHA-256
was `499aef3c048f8118ae1ca0739ca5b1b90400e6096f606fd0254ed26b97f83622`.

The final raw JSON correctly said the environment variable was
`RAGGARD_AGENT_EVIDENCE` and the value was `1`, with the same exact evidence
ID `6cc0f8a89cd6830e9d704909344480290c8ba647608365d922d960a47abec8a5`.
No fence normalization was required. Verified three native local requests,
2,434 prompt and 228 completion tokens reported, 6.626s total completion-call
time; available physical RAM 11,079 MiB before and 11,076 MiB after. Rechecked
actual public Git blob/hash/range and final raw answer independently. Public-code harness and receipt SHA-256 values are recorded with the
verified artifacts.

- Harness SHA-256: `37053093acf255361d1e3d2ccc456fa646d73fa8232def727667b1b84f7e02c3`.
- Receipt SHA-256: `391ffdb7a2f20280e6e4765f2818626c36f6864f93dbf87df919fc4b5c83dc91`.

This is one controlled public-code task, not a comprehensive coding benchmark, domain federation test, or evidence of remote ChatGPT access.

### External record snapshot pilot (not live federation)

An authorized read of the public GitHub PR #29 endpoint at
2026-12-29T15:48:13Z produced a minimal JSONL snapshot containing the source URL,
observation time, title, open/draft status and head/base commit IDs. In a
separate disposable approved catalog, Raggard discovered and re-read that
record alongside a pinned Git implementation source. The verified JSONL
line 1 bytes [0,321) had SHA-256
`dee723f5974827258573404dcbda578833ec202d88fee578918556b2ea80128b`
and recorded `state=open`, `draft=true` **at observation time**. The pinned
code source independently resolved `RAGGARD_AGENT_EVIDENCE` at line 24.
This is real public record data, but Raggard saw a text snapshot, not a
source-native live GitHub connector. The source URL/time are embedded text,
not enforced transport-native freshness or current remote permissions. This
is why the next native adapter should preserve those properties rather than
silently flatten all data into a text index.

### Matched native Git comparator: a deliberately pessimistic result

One distinct local Qwen trial used the same public-code question, model, two
approved pinned files and generation settings, but gave the agent a bounded
native Git literal word/line search instead of Raggard's two-step tools. It
found the same implementation line and verified commit/path/line, source
SHA-256 and correct flag independently. Native final text was a single JSON
Markdown fence (grounded/citation pass after explicitly labelled diagnostic
normalization, **not strict raw JSON pass**).

| One observed task | Raggard discover/read | Native Git search |
| --- | ---: | ---: |
| Model calls | 3 | 2 |
| Reported prompt / completion tokens | 2,434 / 228 | 1,017 / 152 |
| Reported total tokens | 2,662 | 1,169 |
| Sum of local model-call elapsed time | 6.626 s | 4.417 s |
| Grounded fact and citation | pass | pass |
| Strict raw JSON | pass | fail (one fence) |

Native search used about 56% fewer reported total tokens and 33% less summed
model-call elapsed time **in this one task**. Different tool descriptions,
result formats, citation/authority semantics, caching and trial conditions
prevent a general speed/quality claim. For simple already-authorized code
lookup, native search should remain the default. Raggard earns use when
scoped discovery without excerpt disclosure, independent current-source
revalidation, and evidence lifecycle matter; the next experiments should
compare a compact, one-round-trip authorized evidence result for tasks that
need all excerpts, while keeping two-step disclosure available when it is
valuable. No speculative new connector or production-gate change is justified
by this one comparison.

The comparator's separately retained native-search script and actual receipt
SHA-256 values were respectively
`54e348e369e52747b0b61f632b3250891db713f1d241aecb47dba2ab2842c6c` and
`95566b68ad4104ad3f5b666fd7c10104db34ff21f93c532dc72997db9a43b326`.
The returned raw fence, actual matching line, exact commit and source hash
were independently checked; no raw-JSON pass was substituted.


## Compact one-round-trip follow-up

The matched native comparator above motivates a bounded, explicit evidence
mode rather than forcing every agent to call twice. Optional
`context_search(include_excerpts=true)` retrieves exact excerpts together
with existing handles and source hashes/byte ranges, avoiding answer/claims
text duplication. Default metadata discovery and later revalidated
`context_read` remain unchanged. Aggregate text cap 8,192 bytes; every selected
source is reread under the existing authorization and source version checks,
current catalog/index are checked again, and **no new handles or excerpt output
are published if any one fails or the cap is exceeded**. Successful source
reads are not an atomic external snapshot; transient unobserved changes remain
outside this local guarantee. Structured output schema distinguishes the two
modes, including empty results. Tests exercise exact UTF-8, denied/unknown,
invalid option type, cap refusal, and a changed source on re-read leaving no
new handles. The existing local MCP SDK validates both output shapes.

A repeated model-free matched synthetic Git/file transport test returned all
three verified exact excerpts with 2,903 response wire bytes in one tool call;
metadata discovery plus all three reads took 4,624 bytes and four calls. This
is about 37% fewer wire response bytes than reading all separately, similar to
the original one-call query (2,883 bytes); it avoids duplicated answer/claims
and provides revalidated handles without needing a second model round trip.
It is **not** a measured token or latency advantage, and simple direct native
search remains preferable when extra governance is unnecessary. Choose
metadata discovery when the caller should not receive every excerpt.

Linux verification on the compact candidate: **532/532** Nexus tests passed,
with the original strict 100% line, branch and function coverage; Prettier
passed. The real independent SDK 2.3.0 validated compact response shape and
rejected metadata/excerpt-shape mismatches. Independent security review found
no new concrete issue. On the same real pinned public-code search used in the
model comparison, metadata plus one read produced 1,251 structured JSON bytes;
compact returned both candidate lines in 1,160 structured JSON bytes with the
same verified relevant handle/text/source hash. These are structured payload
sizes, not the full duplicated MCP wire representations or token counts.
### Actual matched one-call model result

The compact implementation at exact PR29 third head
`8b1985c44995a2ca95968f1e4ada5b4b7747d641` (tree
`450960b92a01e873c595aab904f2de5c08b6fa75`) was tested in a new isolated Windows
checkout, using the same old pinned public-source commit
`ad6a02efb54aaf58b6aacd570f22092cb19ecc07` and same approved source files/question
as the previous public-code/native comparisons. Local Qwen used one native
`context_search` call with `include_excerpts:true` and selected
`host_entrypoint`; both returned lines were independently verified against
raw Git SHA-256 and byte spans. It correctly chose the actual flag line
24 in `nexus/stdio.mjs`, bytes [432,474), returned the exact issued handle
`6cc0f8a89cd6830e9d704909344480290c8ba647608365d922d960a47abec8a5`, and answered
`RAGGARD_AGENT_EVIDENCE=1` in valid raw JSON. No separate read or normalization
was needed. Verified actual structured response size: 1,160 JSON bytes.

| Same real public-code question | Selective Raggard | Compact Raggard | Native Git |
| --- | ---: | ---: | ---: |
| Model calls | 3 | 2 | 2 |
| Prompt / completion tokens | 2,434 / 228 | 1,344 / 162 | 1,017 / 152 |
| Total reported tokens | 2,662 | 1,506 | 1,169 |
| Summed completion-call elapsed | 6.626 s | 4.595 s | 4.417 s |
| Grounded fact/citation | pass | pass | pass |
| Strict raw JSON | pass | pass | fail (single fence) |

Compact used approximately 43.4% fewer reported tokens and 30.7% less summed
model-call elapsed time than selective on this one task. It still used about
28.8% more reported tokens than native search, with approximately 4% more
summed time. These one-off trials use different tool schemas/results,
instructions and cache conditions and are not a general speed or cost claim.
Use native for simple lookup, compact for immediate bounded authorized
excerpts, and selective for least disclosure.

Windows new compact targeted controls: 3/3 passed (including cap refusal and
all-or-none re-read race), exact new tree verified. Full Windows gates remain
unqualified; the previous indexed hard-link EPERM restriction was not bypassed.
The source checkout was unchanged; temporary synthetic catalog cleaned.
RAM remained about 10.9 GiB available, no service changes or paid fallback.
Actual compact proof script SHA-256
`1db4002c278a719b1ea85ab464db3cc9beddc6044e531cc51ba08fd8789da40e`, and receipt
SHA-256 `fb45f7e904fe67993e5be503bfb7b4725f69b831320ac8e608da13b83f30a657`.
The actual retained raw answer, issued ID and both pinned source spans/hashes
were independently rechecked. This completes the local compact adoption case,
not live multi-domain source federation or remote integration.
