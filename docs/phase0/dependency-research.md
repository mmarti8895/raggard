# Raggard Phase 0 dependency research

Task: RG-P0-OSS. Status: research completed; dependency adoption and exact pins remain gated.

Research date: 2026-12-04 in America/New_York. Retrieval clock check: 2026-12-05T00:35:39Z. Release publication dates below are upstream artifact timestamps, not the research date. This report does not repeat PRD version claims without retrieval.

## Scope and acceptance

This review read AGENTS.md and both PRDs, including the companion's connector, node, workflow, and governance requirements. It covers all 27 explicitly requested candidates, their important bindings, and named optional infrastructure. It compares RAGFlow, TrustGraph, and a thin custom core, and evaluates DSPy and LangGraph runtime boundaries.

Dependencies: approved requirements and actual upstream sources. Scope: read-only research, license text, release metadata, recent activity, security evidence, architecture fit, and replacement cost. Non-goals: installation, upgrades, production code, implementation benchmarks, legal approval, or changing approved requirements. Only temporary research artifacts were written.

Acceptance is a complete inventory with primary evidence and explicit gaps. No library, platform, or version is approved for production by this report. No tests, resolver run, dependency scan, SBOM generation, or compatibility installation occurred.

## Recommendation and its limits

Provisionally adopt narrow maintained components for HTTP, schema validation, MCP, relational storage, vector indexing, analytics, parsing, and telemetry. Own Raggard's authorization intersection, scoped broker, evidence model, versioned node registry, atomic budgets, and approval decision records. These semantics cross all backends and must remain stable when an adapter changes.

Run the required RAGFlow and TrustGraph bake-off before deciding the platform architecture. RAGFlow's observed v1.0.0 metadata requires Python >=3.13,<3.14, which excludes importing that artifact into the proposed Python 3.12 core. An HTTP service adapter avoids sharing a Python environment. TrustGraph's own deployment description names several storage and messaging services, so its operational comparison must include their recovery and upgrade burden. These facts do not establish that either platform fails the requirements.

Use DSPy for a feature-gated RLM experiment behind a Reasoner adapter. Its current RLM source exposes useful tool, model, and interpreter hooks, but its local subcall counter does not implement Raggard's complete shared budget. Compare LangGraph persistence with a typed PostgreSQL DAG executor before choosing. Neither runtime supplies Raggard's authorization or approval policy merely by being installed.

Keep Graphiti, LightRAG, graph backends, ingestion platforms, and OPA optional. Airbyte's observed platform-root license is Elastic License 2.0. Singer is a protocol ecosystem, not one uniform package. A platform or protocol license cannot establish the rights or maintenance of every connector.

## Evidence method

For each repository, the GitHub connector retrieved repository metadata, the latest-release endpoint, up to 100 default-branch commits, and tagged or commit-pinned license and manifest files. The commit query covers 2026-06-07T00:00:00Z through 2026-12-05T00:00:00Z. The 90-day subwindow begins 2026-09-05T00:00:00Z. Counts exclude GitHub Bot authors, logins containing "bot", and unknown author identities. They are conservative observations, not a complete census of human work. A return of 100 means the sample is capped. Commit authors are not necessarily maintainers, and a non-bot commit is not automatically a substantive change.

The report separates abandonment from churn. Risk ratings are engineering judgments based on the observed activity, scope, concentration, and project role. They are not measured probabilities. Full maintainer membership, issue response times, and a classified 90/180-day non-bot census remain open for every selected dependency.

GitHub's latest-release endpoint is not always the latest relevant package: Graphiti returned an MCP server release, Neo4j returned an old alpha, and several projects publish tags without GitHub releases. Additional Git ref checks found pgvector v0.8.7, psycopg 3.3.9, and singer-python v6.9.0. Cached web tag pages showed older versions and were not used as current authority. React redirects from facebook/react to react/react.

The attached evidence.json retains primary URLs, release times, pinned references, bounded activity counts, sample commit URLs, license excerpts, and manifest evidence. License labels below describe retrieved top-level texts only. No transitive license closure, redistribution decision, or vulnerability-free claim follows from them.

## Candidate register

Each candidate's posture is provisional. "Adopt" means reuse is preferred if the unresolved gates pass. Replacement costs are relative engineering estimates, not quoted project durations.

### DSPy

Requirements: FR-05, FR-10, FR-11. Posture: Import through an adapter for a gated RLM spike. Build policy, scope, evidence, and accounting outside DSPy.

Observed release: [3.5.0](https://github.com/stanfordnlp/dspy/releases/tag/3.5.0), published 2026-11-10T16:25:47Z. License: MIT, checked at 3.5.0. [LICENSE](https://raw.githubusercontent.com/stanfordnlp/dspy/3.5.0/LICENSE). Language/runtime: Python with Deno and Pyodide for its default RLM interpreter. Declared baseline: requires-python = ">=3.10, <3.16". This does not establish a working Python 3.12 dependency solution.

Established library; newer RLM implementation. Low abandonment risk, high API churn. The [default-branch sample](https://api.github.com/repos/stanfordnlp/dspy/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 98 observed non-bot commits in 90 days and 98 in 180 days, with 12/12 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/stanfordnlp/dspy/security): Tagged SECURITY.md provides private reporting and best-effort response, without a fixed support SLA. The public advisory listing had no published advisories at retrieval. This is not evidence of absence of vulnerabilities.

Dependency and license complexity: Medium to high. Optional provider packages, vendored LM code, serialization, interpreter downloads, and model metadata need separate review. Replacement cost: Medium behind Reasoner and model-gateway adapters. High if programs, prompts, or saved DSPy objects become public contracts. [Reviewed manifest](https://raw.githubusercontent.com/stanfordnlp/dspy/3.5.0/pyproject.toml).

### RAGFlow

Requirements: FR-01–FR-16, RIH, SCN, WF. Posture: Evaluate as the mandatory platform candidate. Do not import or fork. The observed Python requirement excludes the proposed Python 3.12 process.

Observed release: [v1.0.0](https://github.com/infiniflow/ragflow/releases/tag/v1.0.0), published 2026-11-06T12:31:31Z. License: Apache-2.0, checked at v1.0.0. [LICENSE](https://raw.githubusercontent.com/infiniflow/ragflow/v1.0.0/LICENSE). Language/runtime: Go, Python, and TypeScript platform. Declared baseline: requires-python = ">=3.13,<3.14". This does not establish a working Python 3.12 dependency solution.

Active platform. Low estimated abandonment risk, high migration and API churn. The [default-branch sample](https://api.github.com/repos/infiniflow/ragflow/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 97 observed non-bot commits in 90 days and 97 in 180 days, with 31/31 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/infiniflow/ragflow/security): The advisory listing includes private-canvas authorization bypass and several historical template/parser remote-code-execution issues. Exact affected-version and image-dependency mapping remains open.

Dependency and license complexity: High. Containers, parsers, models, infrastructure services, and frontend dependencies need a platform SBOM. Replacement cost: High for wholesale adoption because chunks, agent definitions, users, and retrieval state require migration. Medium for an HTTP retrieval adapter with canonical export. [Reviewed manifest](https://raw.githubusercontent.com/infiniflow/ragflow/v1.0.0/pyproject.toml).

### TrustGraph

Requirements: FR-01–FR-16, RIH, SCN, WF. Posture: Evaluate second in the platform bake-off. No wholesale adoption before scope, evidence, export, and operational tests.

Observed release: [v2.8.17](https://github.com/trustgraph-ai/trustgraph/releases/tag/v2.8.17), published 2026-09-08T20:38:27Z. License: Apache-2.0, checked at v2.8.17. [LICENSE](https://raw.githubusercontent.com/trustgraph-ai/trustgraph/v2.8.17/LICENSE). Language/runtime: Python packages and container services. Declared baseline: trustgraph-base declares >=3.8; other service packages must be checked independently. This does not establish a working Python 3.12 dependency solution.

Developing platform with a smaller observed contributor set. Medium abandonment risk, high churn. The [default-branch sample](https://api.github.com/repos/trustgraph-ai/trustgraph/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 100 observed non-bot commits in 90 days and 100 in 180 days, with 8/8 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/trustgraph-ai/trustgraph/security): Tagged policy supports the current stable line and covers gateway authorization and deployment configuration. A public N-Quads export-injection advisory exists. Full version mapping remains open.

Dependency and license complexity: High. Its README names Cassandra, Qdrant, S3-compatible Garage, and Pulsar or RabbitMQ. Each service and image needs review. Replacement cost: High if workspace, holon, flow, graph, and storage schemas become authoritative. Medium behind a query/export adapter. [Reviewed manifest](https://raw.githubusercontent.com/trustgraph-ai/trustgraph/v2.8.17/trustgraph-base/pyproject.toml).

### Graphiti

Requirements: FR-03, FR-08, FR-12, FR-16, SCN-06. Posture: Defer P1 adoption. Import only graphiti-core behind MemoryStore after isolation and deletion tests. Do not expose reference servers.

Observed release: [v0.32.1](https://github.com/getzep/graphiti/releases/tag/v0.32.1), published 2026-11-24T16:29:11Z. License: Apache-2.0, checked at v0.32.1. [LICENSE](https://raw.githubusercontent.com/getzep/graphiti/v0.32.1/LICENSE). Language/runtime: Python plus a separately licensed graph backend. Declared baseline: requires-python = ">=3.10,<4". This does not establish a working Python 3.12 dependency solution.

Active pre-1.0 library. Medium abandonment risk, high API/backend churn. The [default-branch sample](https://api.github.com/repos/getzep/graphiti/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 71 observed non-bot commits in 90 days and 71 in 180 days, with 11/11 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/getzep/graphiti/security): Tagged policy states that reference MCP/REST servers lack authentication, authorization, and caller isolation. Published Cypher-injection advisory affects graphiti-core <=0.28.1. Group checks changed again in 0.32.1.

Dependency and license complexity: High when graph, embedding, provider, and optional backend packages are included. Replacement cost: Medium if canonical temporal facts remain in PostgreSQL and graph is rebuildable. High if graph-specific IDs or mutation semantics become authoritative. [Reviewed manifest](https://raw.githubusercontent.com/getzep/graphiti/v0.32.1/pyproject.toml).

### Docling

Requirements: FR-02, FR-08, RIH-05. Posture: Import in an isolated ingestion extra after fixture and resource-limit tests.

Observed release: [v2.156.0](https://github.com/docling-project/docling/releases/tag/v2.156.0), published 2026-12-02T10:11:54Z. License: MIT, checked at v2.156.0. [LICENSE](https://raw.githubusercontent.com/docling-project/docling/v2.156.0/LICENSE). Language/runtime: Python and native/model dependencies. Declared baseline: requires-python = '>=3.10,<4.0'. This does not establish a working Python 3.12 dependency solution.

Active document-conversion project. Low estimated abandonment risk, medium churn. The [default-branch sample](https://api.github.com/repos/docling-project/docling/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 94 observed non-bot commits in 90 days and 94 in 180 days, with 51/51 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/docling-project/docling/security): The security page has a document-conversion threat model and private reporting. It calls for isolated workers; operator page/file/time limits are partly opt-in. Model assets and native parser advisories remain separate.

Dependency and license complexity: High. Native PDF/OCR libraries, model weights, tokenizer assets, and optional converters have independent licenses and vulnerabilities. Replacement cost: Medium. Preserve original bytes and a canonical span/page contract so a different parser can regenerate derived content. [Reviewed manifest](https://raw.githubusercontent.com/docling-project/docling/v2.156.0/pyproject.toml).

### MCP Python SDK

Requirements: FR-01, FR-09, RIH-03, SCN-07. Posture: Adopt official SDK behind gateway adapters. Configure audience validation and independently enforce resource authorization.

Observed release: [v2.3.0](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0), published 2026-10-02T22:02:27Z. License: MIT, checked at v2.3.0. [LICENSE](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v2.3.0/LICENSE). Language/runtime: Python. Declared baseline: requires-python = ">=3.10". This does not establish a working Python 3.12 dependency solution.

Current supported 2.x SDK with a separate 1.x maintenance line. Low abandonment risk, medium/high protocol and API churn. The [default-branch sample](https://api.github.com/repos/modelcontextprotocol/python-sdk/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 49 observed non-bot commits in 90 days and 89 in 180 days, with 3/5 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/modelcontextprotocol/python-sdk/security): Tagged policy supports newest 2.x and newest 1.x maintenance releases. Published advisories cover OAuth, audience checks, redirects, schema-reference fetching, session limits, and task isolation. Pinning alone does not configure audience checks.

Dependency and license complexity: Medium. HTTP, OAuth, schema validation, and transport dependencies are part of the exposure. Replacement cost: Low to medium if all protocol objects terminate at the gateway and domain contracts remain independent. [Reviewed manifest](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v2.3.0/pyproject.toml).

### DuckDB

Requirements: FR-06, FR-08. Posture: Import only in a restricted analytics worker. Build query restrictions and OS isolation.

Observed release: [v2.0.1](https://github.com/duckdb/duckdb/releases/tag/v2.0.1), published 2026-11-20T13:34:16Z. License: MIT, checked at v2.0.1. [LICENSE](https://raw.githubusercontent.com/duckdb/duckdb/v2.0.1/LICENSE). Language/runtime: C++ engine; separate Python binding. Declared baseline: Python binding v2.0.1 declares >=3.11.0; separately retrieved duckdb/duckdb-python. This does not establish a working Python 3.12 dependency solution.

Established engine. Low abandonment risk, medium SQL/runtime churn. The [default-branch sample](https://api.github.com/repos/duckdb/duckdb/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 97 observed non-bot commits in 90 days and 97 in 180 days, with 8/8 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/duckdb/duckdb/security): Tagged policy says the embedded engine has no internal privilege boundary and trusts the host to control executable SQL. Host process isolation, extension policy, and file/network restrictions are required.

Dependency and license complexity: Medium. Native binaries, extensions, filesystem/network access, and data format libraries require review. Replacement cost: Low to medium for SQL over immutable Parquet snapshots. Higher if persistent DuckDB files become sole storage.

### PostgreSQL

Requirements: FR-03, FR-04, FR-08, RIH-04, WF-02, GOV-01. Posture: Adopt a supported server major after extension and restore tests. Prefer reuse over a custom database.

Observed release: [19.0](https://www.postgresql.org/support/versioning/), official support page dates release 2026-11-19. License: PostgreSQL license, checked at REL_19_0. [COPYRIGHT](https://raw.githubusercontent.com/postgres/postgres/REL_19_0/COPYRIGHT). Language/runtime: C server and wire protocol. Declared baseline: External server/extension, not a Python package; client and platform compatibility remain open. This does not establish a working Python 3.12 dependency solution.

Established database with published five-year major-version support. Low abandonment risk, low/medium migration churn. The [default-branch sample](https://api.github.com/repos/postgres/postgres/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 94 observed non-bot commits in 90 days and 94 in 180 days, with 19/19 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/postgres/postgres/security): Official PostgreSQL security and version-support policies were retrieved. Supported major lines receive fixes; extensions and drivers have separate exposure. Exact server/image advisory mapping remains open.

Dependency and license complexity: Medium operational dependencies. Extensions, container base images, backups, and client libraries are separate. Replacement cost: High because RLS, transactions, queues, and schema use are foundational. Portable exports reduce data lock-in but do not remove SQL migration work.

### pgvector

Requirements: FR-04, FR-08. Posture: Adopt conditionally with PostgreSQL. Test filtered ANN recall and authorization before ranking.

Observed release: [v0.8.7](https://github.com/pgvector/pgvector/tree/v0.8.7), tag timestamp 2026-10-01T17:26:23Z. License: PostgreSQL license, checked at v0.8.7. [LICENSE](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.7/LICENSE). Language/runtime: C PostgreSQL extension. Declared baseline: External server/extension, not a Python package; client and platform compatibility remain open. This does not establish a working Python 3.12 dependency solution.

Active focused extension with concentrated authorship in this sample. Medium abandonment risk, low/medium API churn. The [default-branch sample](https://api.github.com/repos/pgvector/pgvector/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 100 observed non-bot commits in 90 days and 100 in 180 days, with 2/2 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/pgvector/pgvector/security): Public security page was retrieved; no root SECURITY.md appeared in the reviewed tree. PostgreSQL's security page lists pgvector within its CNA scope. Extension-version advisory mapping remains open.

Dependency and license complexity: Low package complexity, but PostgreSQL ABI/version support and index behavior matter. Replacement cost: Low to medium behind Retriever. Rebuild embeddings/indexes from canonical vectors and spans.

### Tree-sitter

Requirements: FR-07. Posture: Import optionally for syntax and symbols. Defer language-server semantic references.

Observed release: [v0.27.2](https://github.com/tree-sitter/tree-sitter/releases/tag/v0.27.2), published 2026-11-07T11:03:47Z. License: MIT, checked at v0.27.2. [LICENSE](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.27.2/LICENSE). Language/runtime: C and Rust core; separate Python binding and language grammars. Declared baseline: Python binding v0.27.0 declares >=3.11; language grammar ABI and wheels are not verified. This does not establish a working Python 3.12 dependency solution.

Established parsing ecosystem. Low abandonment risk, medium binding/grammar ABI churn. The [default-branch sample](https://api.github.com/repos/tree-sitter/tree-sitter/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 92 observed non-bot commits in 90 days and 92 in 180 days, with 5/5 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/tree-sitter/tree-sitter/security): Public security page was retrieved; no root policy file appeared in the reviewed tree. Native parser and grammar-specific advisory mapping remains open.

Dependency and license complexity: Medium. Every grammar and Python wheel is a separate artifact and license decision. Replacement cost: Low behind symbol extraction. Regenerate indexes from commit-pinned source.

### Haystack

Requirements: FR-04, FR-05. Posture: Defer overlapping orchestration. Evaluate one retrieval integration only if simpler adapters fail a concrete requirement.

Observed release: [v3.5.0](https://github.com/deepset-ai/haystack/releases/tag/v3.5.0), published 2026-11-10T12:34:55Z. License: Apache-2.0, checked at v3.5.0. [LICENSE](https://raw.githubusercontent.com/deepset-ai/haystack/v3.5.0/LICENSE). Language/runtime: Python. Declared baseline: requires-python = ">=3.11". This does not establish a working Python 3.12 dependency solution.

Active established pipeline project. Low abandonment risk, medium/high major-version churn. The [default-branch sample](https://api.github.com/repos/deepset-ai/haystack/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 55 observed non-bot commits in 90 days and 55 in 180 days, with 44/44 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/deepset-ai/haystack/security): Tagged policy defines a trusted framework execution environment and assigns URL, path, filter, and query validation to the application. Do not treat pipeline components as an isolation boundary.

Dependency and license complexity: Medium to high with integrations and model providers. Replacement cost: Medium/high if pipeline serialization becomes a product format. Lower as one replaceable retrieval adapter. [Reviewed manifest](https://raw.githubusercontent.com/deepset-ai/haystack/v3.5.0/pyproject.toml).

### LangGraph

Requirements: WF-01, WF-02, WF-03, SCN-03. Posture: Evaluate alongside a PostgreSQL DAG executor. Adopt durability only if restart and approval tests justify the extra runtime.

Observed release: [1.2.25](https://github.com/langchain-ai/langgraph/releases/tag/1.2.25), published 2026-12-01T15:43:20Z. License: MIT, checked at 1.2.25. [LICENSE](https://raw.githubusercontent.com/langchain-ai/langgraph/1.2.25/LICENSE). Language/runtime: Python runtime; separate JavaScript ecosystem. Declared baseline: requires-python = ">=3.10". This does not establish a working Python 3.12 dependency solution.

Active established workflow library. Low abandonment risk, medium/high checkpoint and API churn. The [default-branch sample](https://api.github.com/repos/langchain-ai/langgraph/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 78 observed non-bot commits in 90 days and 78 in 180 days, with 15/15 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/langchain-ai/langgraph/security): Public advisories include cross-namespace reads in PostgreSQL/SQLite stores below 3.1.1, SDK authentication issues, and CLI token disclosure. Core version alone does not pin checkpoint or SDK packages.

Dependency and license complexity: Medium/high. Core, checkpoint packages, serializers, SDK, and optional server have separate versions. Replacement cost: Medium/high for in-flight checkpoints and graph definitions. Low only for completed canonical result exports. [Reviewed manifest](https://raw.githubusercontent.com/langchain-ai/langgraph/1.2.25/libs/langgraph/pyproject.toml).

### LlamaIndex

Requirements: RIH-03, RIH-04, FR-04. Posture: Defer umbrella package. Import a selected connector only after its own license, maintenance, and ACL review.

Observed release: [v0.14.26](https://github.com/run-llama/llama_index/releases/tag/v0.14.26), published 2026-11-13T22:38:15Z. License: MIT, checked at v0.14.26. [LICENSE](https://raw.githubusercontent.com/run-llama/llama_index/v0.14.26/LICENSE). Language/runtime: Python umbrella plus independently packaged integrations. Declared baseline: requires-python = ">=3.11,<4.0". This does not establish a working Python 3.12 dependency solution.

Active established ecosystem. Low abandonment risk for core; connector risk varies. High integration churn. The [default-branch sample](https://api.github.com/repos/run-llama/llama_index/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 65 observed non-bot commits in 90 days and 65 in 180 days, with 23/23 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/run-llama/llama_index/security): Tagged policy separates umbrella/core bounty coverage from many integrations. Connector-specific security review remains necessary even for packages in the same monorepo.

Dependency and license complexity: High for umbrella installation. Provider and connector extras can be extensive. Replacement cost: Medium for normalized connector output; high for indexes/workflows serialized in framework types. [Reviewed manifest](https://raw.githubusercontent.com/run-llama/llama_index/v0.14.26/pyproject.toml).

### LightRAG

Requirements: FR-04, FR-12, FR-15. Posture: Defer as a benchmark alternative. Avoid adding it alongside Graphiti without a distinct measured role.

Observed release: [v1.5.8](https://github.com/HKUDS/LightRAG/releases/tag/v1.5.8), published 2026-11-23T22:42:30Z. License: MIT, checked at v1.5.8. [LICENSE](https://raw.githubusercontent.com/HKUDS/LightRAG/v1.5.8/LICENSE). Language/runtime: Python. Declared baseline: requires-python = ">=3.11". This does not establish a working Python 3.12 dependency solution.

Active graph-retrieval project. Medium abandonment risk, high churn. The [default-branch sample](https://api.github.com/repos/HKUDS/LightRAG/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 97 observed non-bot commits in 90 days and 97 in 180 days, with 11/11 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/HKUDS/LightRAG/security): Tagged SECURITY.md supplies private reporting but still lists support for 1.3.x while the observed release is 1.5.8. This support-policy inconsistency needs clarification.

Dependency and license complexity: High with extraction models and graph/vector backends. Replacement cost: Medium/high. Entity merging, chunk IDs, graph schema, and cached extraction results need migration. [Reviewed manifest](https://raw.githubusercontent.com/HKUDS/LightRAG/v1.5.8/pyproject.toml).

### Original RLM

Requirements: FR-11, FR-15. Posture: Use as a research reference and optional evaluation baseline. Do not adopt its defaults as isolation guarantees.

Observed release: [v0.1.3](https://github.com/alexzhang13/rlm/releases/tag/v0.1.3), published 2026-06-26T01:03:02Z. License: MIT, checked at v0.1.3. [LICENSE](https://raw.githubusercontent.com/alexzhang13/rlm/v0.1.3/LICENSE). Language/runtime: Python. Declared baseline: requires-python = ">=3.11". This does not establish a working Python 3.12 dependency solution.

Research implementation with 20 observed commits in the 180-day window. Medium/high abandonment risk, high design churn. The [default-branch sample](https://api.github.com/repos/alexzhang13/rlm/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 13 observed non-bot commits in 90 days and 20 in 180 days, with 3/3 distinct observed authors respectively. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/alexzhang13/rlm/security): Security page was retrieved and the tagged tree has no root SECURITY.md. No supported production security boundary was established.

Dependency and license complexity: Medium/high depending on model SDKs and execution environment. Replacement cost: Medium for reference algorithms; high if its execution environment becomes the safety boundary. [Reviewed manifest](https://raw.githubusercontent.com/alexzhang13/rlm/v0.1.3/pyproject.toml).

### FastAPI

Requirements: FR-09, RIH-01, SCN-07. Posture: Adopt for REST. Build explicit auth, limits, idempotency, and authorization in application services.

Observed release: [0.165.1](https://github.com/fastapi/fastapi/releases/tag/0.165.1), published 2026-12-03T13:10:50Z. License: MIT, checked at 0.165.1. [LICENSE](https://raw.githubusercontent.com/fastapi/fastapi/0.165.1/LICENSE). Language/runtime: Python ASGI framework. Declared baseline: requires-python = ">=3.11". This does not establish a working Python 3.12 dependency solution.

Established active API project. Low abandonment risk with concentrated maintainer activity; medium churn. The [default-branch sample](https://api.github.com/repos/fastapi/fastapi/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 8 observed non-bot commits in 90 days and 8 in 180 days, with 2/2 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/fastapi/fastapi/security): Security page supports recent versions and documented usage. It lists a November 2026 request-parameter denial-of-service advisory. Starlette, ASGI server, and multipart dependencies need independent mapping.

Dependency and license complexity: Medium. Starlette, ASGI server, multipart, validation, and optional UI tooling require a combined lock. Replacement cost: Medium if endpoint code contains framework types. Lower with transport-only adapters. [Reviewed manifest](https://raw.githubusercontent.com/fastapi/fastapi/0.165.1/pyproject.toml).

### Pydantic

Requirements: FR-09, SCN-05, WF-01. Posture: Adopt at boundaries. Use explicit strictness and test coercion, recursive input, and schema limits.

Observed release: [v2.14.4](https://github.com/pydantic/pydantic/releases/tag/v2.14.4), published 2026-11-19T13:50:36Z. License: MIT, checked at v2.14.4. [LICENSE](https://raw.githubusercontent.com/pydantic/pydantic/v2.14.4/LICENSE). Language/runtime: Python with Rust pydantic-core. Declared baseline: requires-python = '>=3.10'. This does not establish a working Python 3.12 dependency solution.

Established active validation project. Low abandonment risk, medium schema/coercion churn. The [default-branch sample](https://api.github.com/repos/pydantic/pydantic/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 82 observed non-bot commits in 90 days and 82 in 180 days, with 23/23 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/pydantic/pydantic/security): Tagged policy provides private reporting, a threat model, and a latest-minor support policy. Validation is not authorization, and native-core advisories must be checked separately.

Dependency and license complexity: Medium. Native wheels and pydantic-core version must match platform and Python. Replacement cost: Medium because schemas are widespread. Keep canonical JSON Schema and contract fixtures independent of implementation internals. [Reviewed manifest](https://raw.githubusercontent.com/pydantic/pydantic/v2.14.4/pyproject.toml).

### psycopg

Requirements: FR-06, RIH-03, WF-02. Posture: Adopt after distribution-mode and license acceptance. Choose pure/C/binary variant deliberately and lock the pool separately.

Observed release: [3.3.9](https://github.com/psycopg/psycopg/tree/3.3.9), tag timestamp 2026-11-11T22:50:29Z. License: LGPL-3.0 license text; package metadata identifies LGPL-3.0-only, checked at 3.3.9. [LICENSE.txt](https://raw.githubusercontent.com/psycopg/psycopg/3.3.9/LICENSE.txt). Language/runtime: Python; optional C or bundled-binary implementation. Declared baseline: psycopg subpackage declares >=3.10; wheel/system-libpq variant still unresolved. This does not establish a working Python 3.12 dependency solution.

Established active PostgreSQL driver with concentrated maintainership. Low/medium abandonment risk, low/medium churn. The [default-branch sample](https://api.github.com/repos/psycopg/psycopg/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 100 observed non-bot commits in 90 days and 100 in 180 days, with 11/11 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/psycopg/psycopg/security): Public security page was retrieved; no root policy file appeared in the reviewed tree. libpq, binary-wheel libraries, connection pool, and SQL application logic need separate review.

Dependency and license complexity: Medium. libpq, OpenSSL, binary wheels, and pool packages have separate notices and updates. Replacement cost: Low/medium behind a repository layer using parameterized SQL. [Reviewed manifest](https://raw.githubusercontent.com/psycopg/psycopg/3.3.9/psycopg/pyproject.toml).

### dlt

Requirements: RIH-03, RIH-04, RIH-05. Posture: Defer broad adoption. Evaluate one incremental source in an isolated connector worker when native code becomes substantial.

Observed release: [1.33.0](https://github.com/dlt-hub/dlt/releases/tag/1.33.0), published 2026-12-02T23:00:18Z. License: Apache-2.0, checked at 1.33.0. [LICENSE.txt](https://raw.githubusercontent.com/dlt-hub/dlt/1.33.0/LICENSE.txt). Language/runtime: Python. Declared baseline: requires-python = ">=3.10, <3.15". This does not establish a working Python 3.12 dependency solution.

Active ingestion library. Low/medium abandonment risk, medium churn. The [default-branch sample](https://api.github.com/repos/dlt-hub/dlt/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 97 observed non-bot commits in 90 days and 97 in 180 days, with 29/29 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/dlt-hub/dlt/security): Public security page was retrieved; no root policy file appeared in the reviewed tree. Connector credential handling, schema inference, and source/destination extras need separate advisory review.

Dependency and license complexity: Medium/high with source and destination extras. Replacement cost: Medium. Cursor/state and schema inference rules must map to Raggard's checkpoint and quarantine contract. [Reviewed manifest](https://raw.githubusercontent.com/dlt-hub/dlt/1.33.0/pyproject.toml).

### Airbyte

Requirements: RIH-03, RIH-04. Posture: Defer full platform. Evaluate a named connector only when needed and independently licensed. Commercial redistribution remains unresolved.

Observed release: [v2.0.0](https://github.com/airbytehq/airbyte/releases/tag/v2.0.0), published 2025-10-15T21:21:41Z. License: Elastic License 2.0 at platform root, checked at v2.0.0. [LICENSE](https://raw.githubusercontent.com/airbytehq/airbyte/v2.0.0/LICENSE), [LICENSE_SHORT](https://raw.githubusercontent.com/airbytehq/airbyte/v2.0.0/LICENSE_SHORT). Language/runtime: Java/Kotlin, Python, TypeScript, and connector containers. Declared baseline: Not a Python runtime package; exact Node/browser/toolchain or native platform support remains open. This does not establish a working Python 3.12 dependency solution.

Active multi-component platform; latest GitHub release endpoint alone is stale. Low/medium abandonment risk, high connector/platform churn. The [default-branch sample](https://api.github.com/repos/airbytehq/airbyte/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 85 observed non-bot commits in 90 days and 85 in 180 days, with 14/14 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/airbytehq/airbyte/security): Public security page was retrieved. Connector and platform image advisories are not covered by a review of the repository-root license or old release endpoint.

Dependency and license complexity: Very high. Connector CDKs, individual connectors, images, and service licenses cannot be inferred from the root. Replacement cost: High for platform state, connector configurations, and external deployment. Medium for isolated record import with canonical checkpoints.

### Meltano

Requirements: RIH-03, RIH-04. Posture: Defer overlapping orchestration. Prefer individual connector reuse over adding another control plane.

Observed release: [v4.4.1](https://github.com/meltano/meltano/releases/tag/v4.4.1), published 2026-10-07T10:57:42Z. License: MIT, checked at v4.4.1. [LICENSE](https://raw.githubusercontent.com/meltano/meltano/v4.4.1/LICENSE). Language/runtime: Python orchestration CLI. Declared baseline: requires-python = ">=3.10". This does not establish a working Python 3.12 dependency solution.

Active project. Low/medium abandonment risk, medium CLI/configuration churn. The [default-branch sample](https://api.github.com/repos/meltano/meltano/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 63 observed non-bot commits in 90 days and 63 in 180 days, with 8/8 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/meltano/meltano/security): Public security page was retrieved; no root policy file appeared in the reviewed tree. Plugins and taps execute trusted installed code and need separate constraints.

Dependency and license complexity: High when it manages tap, target, transformation, and plugin environments. Replacement cost: Medium/high if Meltano owns schedules and state. Lower for a separately operated tap adapter. [Reviewed manifest](https://raw.githubusercontent.com/meltano/meltano/v4.4.1/pyproject.toml).

### Singer

Requirements: RIH-03, RIH-04, RIH-05. Posture: Defer singer-python in core. If a tap is justified, isolate its environment and compare maintained Meltano Singer SDK implementation.

Observed release: [v6.9.0](https://github.com/singer-io/singer-python/tree/v6.9.0), tag timestamp 2026-11-02T15:09:41Z. License: Apache-2.0 for singer-python only, checked at v6.9.0. [LICENSE](https://raw.githubusercontent.com/singer-io/singer-python/v6.9.0/LICENSE). Language/runtime: Singer protocol ecosystem; singer-python is one Python utility package. Declared baseline: No explicit python_requires found in reviewed setup.py; Python 3.12 remains unresolved. This does not establish a working Python 3.12 dependency solution.

One observed non-bot commit in 180 days. Medium/high risk for this implementation, not proof that the protocol or every tap is abandoned. The [default-branch sample](https://api.github.com/repos/singer-io/singer-python/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 1 observed non-bot commits in 90 days and 1 in 180 days, with 1/1 distinct observed authors respectively. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/singer-io/singer-python/security): Public security page was retrieved; no root policy file appeared in the reviewed tree. The observed old jsonschema major constraint is a concrete resolver and security-review concern.

Dependency and license complexity: Variable/high. Each tap and target has independent maintenance, license, auth behavior, and dependency pins. Replacement cost: Medium for records and state mapping. High for connector-specific bookmarks, deletion semantics, and custom discovery. [Reviewed manifest](https://raw.githubusercontent.com/singer-io/singer-python/v6.9.0/setup.py).

### Open Policy Agent

Requirements: SCN-03, GOV-01. Posture: Defer external service until simple deterministic RBAC/ABAC becomes insufficient. Build a narrow policy interface now.

Observed release: [v1.23.0](https://github.com/open-policy-agent/opa/releases/tag/v1.23.0), published 2026-11-26T18:16:54Z. License: Apache-2.0, checked at v1.23.0. [LICENSE](https://raw.githubusercontent.com/open-policy-agent/opa/v1.23.0/LICENSE). Language/runtime: Go service or embedded/WASM policy runtime; Rego policies. Declared baseline: External server/extension, not a Python package; client and platform compatibility remain open. This does not establish a working Python 3.12 dependency solution.

Established active policy project. Low abandonment risk, medium policy/runtime churn. The [default-branch sample](https://api.github.com/repos/open-policy-agent/opa/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 87 observed non-bot commits in 90 days and 87 in 180 days, with 23/23 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/open-policy-agent/opa/security): Tagged SECURITY.md points to OPA's dedicated security policy. Policy bundle provenance, evaluator endpoints, and fail-closed behavior require application tests.

Dependency and license complexity: Medium for service/runtime and signed policy bundles. Replacement cost: Medium/high for a large Rego policy corpus. Keep the authorization decision contract and policy fixtures independent.

### React

Requirements: RIH-01, SCN-01, SCN-07. Posture: Adopt for the companion management UI if the UI plan confirms it. Keep it outside the Python core.

Observed release: [v19.3.1](https://github.com/react/react/releases/tag/v19.3.1), published 2026-10-14T17:06:15Z. License: MIT, checked at v19.3.1. [LICENSE](https://raw.githubusercontent.com/react/react/v19.3.1/LICENSE). Language/runtime: JavaScript UI library. Declared baseline: Not a Python runtime package; exact Node/browser/toolchain or native platform support remains open. This does not establish a working Python 3.12 dependency solution.

Established active UI ecosystem. Low abandonment risk, medium framework/toolchain churn. The [default-branch sample](https://api.github.com/repos/react/react/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 100 observed non-bot commits in 90 days and 100 in 180 days, with 26/26 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/react/react/security): Tagged SECURITY.md and the public security page were retrieved. Any server-rendering or server-component package requires its own version/advisory review; a thin browser UI does not imply such a server is needed.

Dependency and license complexity: Low core runtime, potentially high build tooling and component-kit tree. Replacement cost: Medium/high for UI components, low for stable REST contracts. [Reviewed manifest](https://raw.githubusercontent.com/react/react/v19.3.1/package.json).

### TypeScript

Requirements: RIH-01, SCN-07. Posture: Adopt as UI build tooling after exact npm artifact and Node compatibility checks. Not a Python runtime dependency.

Observed release: [v7.0.2](https://github.com/microsoft/TypeScript/releases/tag/v7.0.2), published 2026-08-20T18:09:49Z. License: Apache-2.0, checked at v7.0.2. [LICENSE.txt](https://raw.githubusercontent.com/microsoft/TypeScript/v7.0.2/LICENSE.txt). Language/runtime: JavaScript/TypeScript compiler tooling; native compiler transition must be checked. Declared baseline: Not a Python runtime package; exact Node/browser/toolchain or native platform support remains open. This does not establish a working Python 3.12 dependency solution.

Established active language tooling. Low abandonment risk, medium compiler migration churn. The [default-branch sample](https://api.github.com/repos/microsoft/TypeScript/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 90 observed non-bot commits in 90 days and 90 in 180 days, with 17/17 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/microsoft/TypeScript/security): Tagged policy routes reports to Microsoft's security response process. Build-time compiler and npm toolchain exposure must be reviewed separately from served browser code.

Dependency and license complexity: Low compiler runtime tree relative to a full frontend toolchain; native packages and third-party notices remain separate. Replacement cost: Low/medium if output is standard JavaScript and API schemas are transport-independent. [Reviewed manifest](https://raw.githubusercontent.com/microsoft/TypeScript/v7.0.2/package.json).

### OpenTelemetry

Requirements: FR-10, GOV-01, GOV-02. Posture: Adopt minimal API/SDK and selected exporter. Build redaction, cardinality, and tenant-safe trace rules.

Observed release: [v1.46.1](https://github.com/open-telemetry/opentelemetry-python/releases/tag/v1.46.1), published 2026-12-04T21:26:20Z. License: Apache-2.0, checked at v1.46.1. [LICENSE](https://raw.githubusercontent.com/open-telemetry/opentelemetry-python/v1.46.1/LICENSE). Language/runtime: Python API/SDK; optional exporters and collector. Declared baseline: requires-python = ">=3.10". This does not establish a working Python 3.12 dependency solution.

Established active multi-language ecosystem. Low abandonment risk, medium instrumentation/semantic-convention churn. The [default-branch sample](https://api.github.com/repos/open-telemetry/opentelemetry-python/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 77 observed non-bot commits in 90 days and 77 in 180 days, with 30/30 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/open-telemetry/opentelemetry-python/security): The organization security policy was retrieved. It limits supported versions and warns that default settings do not promise resistance to availability attacks. Exported attributes and credentials need application controls.

Dependency and license complexity: Medium/high with exporters and automatic instrumentation. Collector images are separate artifacts. Replacement cost: Low/medium with OTLP and narrow instrumentation wrappers. Higher with backend-specific dashboards. [Reviewed manifest](https://raw.githubusercontent.com/open-telemetry/opentelemetry-python/v1.46.1/pyproject.toml).

### uv

Requirements: Core dependency governance. Posture: Adopt as development/build tooling, not a Raggard runtime import. Lock interpreter and package artifacts separately.

Observed release: [0.13.13](https://github.com/astral-sh/uv/releases/tag/0.13.13), published 2026-12-04T15:28:05Z. License: MIT OR Apache-2.0, checked at 0.13.13. [LICENSE-MIT](https://raw.githubusercontent.com/astral-sh/uv/0.13.13/LICENSE-MIT), [LICENSE-APACHE](https://raw.githubusercontent.com/astral-sh/uv/0.13.13/LICENSE-APACHE). Language/runtime: Rust executable with Python distribution wrappers. Declared baseline: requires-python = ">=3.8". This does not establish a working Python 3.12 dependency solution.

Active package tooling. Low abandonment risk, medium CLI/lock-format churn. The [default-branch sample](https://api.github.com/repos/astral-sh/uv/commits?since=2026-06-07T00:00:00Z&until=2026-12-05T00:00:00Z&per_page=100) contains 67 observed non-bot commits in 90 days and 67 in 180 days, with 13/13 distinct observed authors respectively; the 100-commit fetch is capped. Maintainer membership and issue responsiveness are unresolved.

[Security evidence](https://github.com/astral-sh/uv/security): Tagged policy explicitly notes that package installation and builds can execute code. Frozen locks and hashes improve reproducibility but do not make untrusted build backends safe.

Dependency and license complexity: Medium build supply-chain exposure. uv can execute Python and build backends; lockfiles do not sandbox builds. Replacement cost: Low/medium using standards-based pyproject and lock export; preserve reproducible installer bootstrap. [Reviewed manifest](https://raw.githubusercontent.com/astral-sh/uv/0.13.13/pyproject.toml).

## Concrete security findings that affect adoption

These are examples of published upstream issues, not a complete vulnerability scan.

| Candidate | Primary evidence | Consequence for Raggard |
|---|---|---|
| MCP SDK | [GHSA-w4fh-qvv9-3v23](https://github.com/modelcontextprotocol/python-sdk/security/advisories/GHSA-w4fh-qvv9-3v23) lists affected 2.0.0–2.1.1 and 1.10.0–1.29.1, with fixes in 2.2.0 and 1.30.0. | Upgrading alone does not enable audience checking. The advisory requires validate_token_resource=True plus resource_server_url and AccessToken.resource, or equivalent audience enforcement in the verifier. Add a wrong-audience token test. |
| LangGraph stores | [GHSA-47pj-3jcm-6whg](https://github.com/langchain-ai/langgraph/security/advisories/GHSA-47pj-3jcm-6whg) affects checkpoint-postgres and checkpoint-sqlite below 3.1.1. | Prefix matching could cross namespace boundaries. Tenant IDs and checkpoint namespaces must not substitute for authorization. Test sibling prefixes and wildcard characters. |
| Graphiti | [GHSA-gg5m-55jj-8m5g](https://github.com/getzep/graphiti/security/advisories/GHSA-gg5m-55jj-8m5g) lists graphiti-core <=0.28.1 and a fix in 0.28.2. | Untrusted labels could reach Cypher construction. Keep broker argument validation and constrained graph credentials even after a patch. |
| Graphiti | [0.32.1 release](https://github.com/getzep/graphiti/releases/tag/v0.32.1) changes UUID/group enforcement and removes Kuzu. | Test cross-group UUID reads and writes, defaults, ingestion, deletion, and every backend. A group identifier alone is not a proven tenant boundary. |
| RAGFlow | [Maintainer advisories](https://github.com/infiniflow/ragflow/security/advisories) include private-canvas authorization bypass, template execution, and parser path issues. | Run the platform behind constrained identities and evaluate all exposed API paths, not only the UI. Map exact image/package versions to every relevant advisory before trial data is used. |
| Docling | [Security policy](https://github.com/docling-project/docling/security) describes document limits and their scope. | Set file/page/time limits and terminate the worker externally; a time check between stages cannot stop a stuck native operation. |
| DuckDB | [Tagged security policy](https://github.com/duckdb/duckdb/blob/v2.0.1/SECURITY.md) gives the engine the host process's privileges. | Read-only SQL syntax alone is not a filesystem, network, or CPU boundary. Use approved snapshots in a separately constrained worker. |

A newer package version may exclude one advisory's affected range while still being unsafe under the selected configuration. This report has no installed dependency graph, so it cannot conclude that any proposed lock is free of critical or high findings.

## Platform comparison

The PRDs require the same source snapshots, model, permissions, and budgets for the bake-off. They specify weights of 30% quality, 25% evidence/ACL fidelity, 15% operations, 15% portability, and 15% latency/cost. No weighted scores were measured here. The proposed 80/100 adoption threshold remains an unexecuted acceptance gate.

| Requirement | RAGFlow | TrustGraph | Thin custom core |
|---|---|---|---|
| Ingestion and hybrid retrieval | Strong reason to trial the existing platform. Verify exact parsing, immutable spans, source revision retention, filtered retrieval, and delete semantics through its APIs. | Trial existing document/graph processing and retrieval. Verify source-level rather than collection-only access enforcement. | Canonical spans plus PostgreSQL full-text/vector search are a focused baseline, but all quality and scaling claims require implementation and measurement. |
| Live authoritative SQL and allowlisted tools | API presence does not prove read-only enforcement, current authorization, source-native versions, or exportable calculations. Contract tests needed. | Graph provenance does not prove live resource authorization or permitted read-only tool dispatch. Contract tests needed. | Broker can be designed around the requirements, but design intent is not a passed test. |
| Versioned specialized nodes and explicit workflow mapping | Existing agent features may help; prove immutable version selection, input/output validation, no global mutation, and mapped-only handoffs. | Context/workspace features may help; prove the same Raggard node/version and isolation semantics. | Own narrow node manifests and compilation. Extra engineering burden includes publish races, rollback, and schema migration. |
| Shared recursive budgets and sandbox | Must prove that root, nested, retry, streaming, and parallel calls cannot bypass one broker and budget. | Same proof required for every runtime service and provider path. | DSPy adapter and model gateway offer control points, but no executable proof exists yet. |
| Approval durability | Prove worker release while waiting, decision identity, expiry, and authorization recheck on resume. | Same proof required across the platform's messaging and state services. | PostgreSQL state can represent the requirements; implementing crash-safe transitions remains substantial work. |
| Operation on the proposed single server | Measure actual services, memory, model/parser assets, restore, and upgrade effort. v1.0.0 Python metadata excludes in-process Python 3.12 use. | README describes a multi-service deployment. Measure total footprint and recovery dependencies. | Fewer required service types are a design advantage, not a performance result. Separate execution and ingestion isolation still adds processes. |
| Portability | Require canonical document, span, ACL, provenance, graph, and agent-state exports; do not accept only provider IDs or rendered citations. | Require equivalent exports and provenance mapping for graph/context structures. | Canonical records and rebuildable derived views are owned by design; prove an export/restore round trip. |
| License and security | Root Apache-2.0 verified. Image, model, backend, and parser terms plus advisories remain open. | Root Apache-2.0 verified. Service and image terms plus advisories remain open. | Smaller direct dependency choices still require a complete lock, SBOM, source notices, and configuration review. |

Platform posture remains undecided. If a platform passes every mandatory gate and the measured quality/operations threshold, adopt its API or the whole platform according to the PRD. If it cannot preserve scope and evidence, use a thin core and keep the platform behind an optional adapter. Neither source-code size nor a feature checklist establishes a winner.

Primary architecture evidence: [RAGFlow repository](https://github.com/infiniflow/ragflow), [v1.0.0 manifest](https://github.com/infiniflow/ragflow/blob/v1.0.0/pyproject.toml), [TrustGraph tagged README](https://github.com/trustgraph-ai/trustgraph/blob/v2.8.17/README.md).

## DSPy RLM interception assessment

The inspected [RLM source at 3.5.0](https://github.com/stanfordnlp/dspy/blob/3.5.0/dspy/predict/rlm.py) accepts tools, sub_lm, interpreter_factory, max_iters, max_llm_calls, and max_output_chars. It injects invocation tools into the interpreter and shuts down interpreters it creates. Its internal subcall budget uses a lock and reserves batches before dispatch. The source also connects sandbox DSPy calls and sub-agents to a host LM path.

Those are useful integration points. They do not establish the complete Raggard contract. The internal counter is created for a forward execution and counts sub-LLM calls. Raggard also needs root calls, total tokens, estimated and actual cost, tool operations, recursion depth, output size, elapsed time, parallel branches, and shared parent limits.

The adapter spike must prove these boundaries before FR-11 is enabled:

1. Root prediction, sub_lm, batch calls, sandbox-created modules, retries, fallback providers, and streaming all pass through one provider gateway. Unknown prices fail closed for paid cost-capped execution. Reserve budget before dispatch and reconcile usage afterward.
2. Every callable supplied to the interpreter is a typed broker operation. Reauthorize its resource and evidence access on every call. Tool names or Python closures must not capture unscoped clients or credentials.
3. A fresh interpreter and invocation envelope are used for each isolated execution. Pool reuse must demonstrate reset of variables, history, tools, scratch data, and credentials across tenants and nodes.
4. Cancellation and timeout terminate interpreter work and prevent further model/tool dispatch. Parent budget exhaustion must stop parallel descendants, not merely raise in one branch.
5. DSPy callbacks and tracing are observation hooks unless a test proves pre-dispatch rejection. Avoid depending on the private internal budget class as the public enforcement API.
6. Provider routing, global configuration, caches, history persistence, and saved programs must not leak context or turn a revoked source into a cache hit.

The [default interpreter source](https://github.com/stanfordnlp/dspy/blob/3.5.0/dspy/primitives/python_interpreter.py) uses Deno/Pyodide, validates a Deno 2.x range, and constructs explicit read permissions for runtime assets. Network and writable paths are configurable. Bootstrap/cache operations and execution must be separated: prepare reviewed runtime assets in a trusted build step, then run without ambient egress, host mounts, or credentials. Review Deno, Pyodide, interpreter bundles, transitive packages, and model assets as distinct artifacts. The default interpreter is not an independently verified shared-tenant security boundary.

An adapter should use the documented interpreter factory and model interfaces rather than fork DSPy. If required pre-dispatch interception cannot be proven on the pinned artifact, keep RLM disabled and ship deterministic retrieval plus a bounded broker-driven tool loop. The original RLM repository remains useful for behavioral comparison; adopting another research runtime does not resolve the same budget and sandbox obligations.

The [DSPy 3.5.0 release](https://github.com/stanfordnlp/dspy/releases/tag/3.5.0) explicitly changes prompts, defaults, LM execution, and interpreter behavior. The retrieved tagged pyproject still contains a 3.4.1 version field while the release is labeled 3.5.0. This discrepancy needs wheel/source provenance verification before pinning. No inference about the contents of an uninspected PyPI wheel is made here.

## LangGraph versus a narrow DAG executor

LangGraph provides persisted thread state through checkpointers and durable interrupts for human input. Its documentation also describes cross-thread stores. A Raggard workflow can use checkpointing without enabling broad shared memory. [Persistence documentation](https://docs.langchain.com/oss/python/langgraph/persistence).

An interrupt needs persistent checkpoint storage and a stable thread identity. Resumption re-enters node execution, so side effects before an interrupt must be idempotent. Approval is therefore not equivalent to passing a value back into a graph: Raggard must authenticate the approver, validate the decision revision and expiry, reauthorize sources, and record an append-only decision. [Interrupt documentation](https://docs.langchain.com/oss/python/langgraph/interrupts).

| Option | Benefits | Costs and required proof | Posture |
|---|---|---|---|
| LangGraph library with PostgreSQL checkpoint adapter | Existing checkpoint, retry, interrupt, and parallel-state machinery. | Separate package versions, serializer review, checkpoint migration, namespace authorization, restart behavior, mapped-only state, and per-node context isolation. Avoid automatic shared conversation memory. | Evaluate with the same workflow fixtures as the custom option. Do not add its server/SaaS merely to use the library. |
| Python graphlib plus an application-owned PostgreSQL run ledger | Standard-library DAG validation, explicit node transitions, and direct alignment with existing leased jobs. | Raggard owns durable scheduling, lost-lease recovery, safe retries, joins, cancellation, approvals, version pinning, and migrations. graphlib itself supplies no durability. | Provisional simplest architecture for the fixed P0 DAG scope, subject to a real crash/restart prototype. |
| In-memory asyncio DAG | Small execution loop and useful deterministic unit-test fixture. | Loses state across process death and cannot satisfy durable approval or job recovery alone. | Reference implementation only; not sufficient for WF-02/WF-03. |
| Multiple overlapping orchestration frameworks | No demonstrated requirement benefit. | Duplicate state, retry, budget, tracing, and upgrade semantics. | Defer. |

Both viable options must pass kill/restart after durable output but before acknowledgement, duplicate delivery, stale approval, revoked evidence during wait, parallel budget exhaustion, cancellation, and node-version rollback tests. Do not implement a generic workflow engine beyond the PRD DAG scope. Do not adopt LangGraph solely because it advertises durable execution.

## Bindings and optional graph backends

These components have separate release and licensing decisions from their parent library.

| Component | Retrieved evidence | Assessment |
|---|---|---|
| DuckDB Python binding | [v2.0.1 manifest](https://github.com/duckdb/duckdb-python/blob/v2.0.1/pyproject.toml), Python >=3.11.0; [MIT license](https://github.com/duckdb/duckdb-python/blob/v2.0.1/LICENSE). | Python 3.12 falls within declared metadata. Native wheel availability, extension policy, and platform execution remain untested. |
| Tree-sitter Python binding | [v0.27.0 manifest](https://github.com/tree-sitter/py-tree-sitter/blob/v0.27.0/pyproject.toml), Python >=3.11; [MIT license](https://github.com/tree-sitter/py-tree-sitter/blob/v0.27.0/LICENSE). | Bindings and grammars must match runtime ABI. No grammar packages are selected. |
| Meltano Singer SDK | [v0.54.9 manifest](https://github.com/meltano/sdk/blob/v0.54.9/pyproject.toml), Python >=3.10; [Apache-2.0 license](https://github.com/meltano/sdk/blob/v0.54.9/LICENSE). | Distinct from singer-python and the protocol. Active sample supports evaluating it for a new tap, but every reused tap still needs review. |
| Neo4j | [Repository](https://github.com/neo4j/neo4j) identifies GPL-3.0 for community code and the 2026.10 default branch. The latest-release API returned a 2017 alpha, so no current production release was established. | Mature external Java database, low estimated abandonment risk, medium upgrade churn. Exact chosen version, community/enterprise edition, license at that artifact, driver, Java runtime, backup, and redistribution terms remain unresolved. Medium/high replacement cost due to Cypher and index semantics. Defer. |
| FalkorDB | [v6.2.1 LICENSE](https://github.com/FalkorDB/FalkorDB/blob/v6.2.1/LICENSE) explicitly offers SSPL-1.0 or AGPL-3.0-only. Latest observed release published 2026-11-24. | Active C-based service, medium abandonment risk and medium/high churn. Separate server/client/embedded package licenses and tenant isolation tests required. Medium/high replacement cost. Defer. |
| Kuzu | [Repository metadata](https://api.github.com/repos/kuzudb/kuzu) reports archived=true, no commits returned in the review window; [v0.11.3 MIT license](https://github.com/kuzudb/kuzu/blob/v0.11.3/LICENSE), release 2025-10-10. | High abandonment risk. Graphiti 0.32.1 removed its driver. Reject for new Graphiti adoption unless a separately reviewed maintained fork and compatibility case justify reconsideration. |
| Relate | [Graphiti manifest](https://github.com/getzep/graphiti/blob/v0.32.1/pyproject.toml) pins relate-db==1.0.1 for Python >=3.11; [package page](https://pypi.org/project/relate-db/) was retrieved. | Embedded backend deserves a separate investigation. Exact selected artifact license, provenance, current maintenance, security policy, wheel matrix, and replacement behavior were not established. Do not select it because the Graphiti extra exists. |
| Amazon Neptune | [Graphiti backend documentation](https://github.com/getzep/graphiti/blob/v0.32.1/README.md) names Neptune and related OpenSearch dependencies. | Managed proprietary service, not an OSS server dependency. Defer cloud cost, region, identity, data residency, SDK, and portability review until explicitly needed. |

Graphiti's Apache-2.0 license does not relicense Neo4j, FalkorDB, Kuzu, Relate, or their drivers. The graph backend remains unselected. Canonical temporal facts and evidence must remain exportable and independent of its IDs.

## Other named infrastructure and format distinctions

The PRDs name additional infrastructure, tools, protocols, and source systems. They are not all application dependencies. These records prevent an accidental claim that naming a source means deploying its server.

| Name | Evidence and current posture |
|---|---|
| Elasticsearch | [v9.5.7 root license](https://github.com/elastic/elasticsearch/blob/v9.5.7/LICENSE.txt) was retrieved. Source/distribution licensing has multiple terms and must be checked for the chosen artifact; no single permissive license conclusion is made. Java service, active sample, low abandonment and medium churn. Defer P1 connector/server selection; high operational and index migration cost. |
| OpenSearch | [3.10.1 Apache-2.0 license](https://github.com/opensearch-project/OpenSearch/blob/3.10.1/LICENSE.txt) and security policy retrieved. Java service with active sample, low abandonment and medium churn. Defer P1 source connector or alternate search backend until lexical recall requires it; medium/high migration cost. |
| Kafka | [Repository](https://github.com/apache/kafka) and stable tag refs show 4.4.0; [license at reviewed commit](https://github.com/apache/kafka/blob/33ad0889c237a5aa686810ad51ca737d873a87c9/LICENSE) is Apache-2.0, with separate binary notices. JVM service, active sample, low abandonment and medium churn. Defer streaming to P1; connector/client versions and security mapping remain open. |
| Vault | [v2.2.2 license](https://github.com/hashicorp/vault/blob/v2.2.2/LICENSE) is Business Source License 1.1 with an additional-use grant and later MPL-2.0 change terms. Go service, active sample, low abandonment and medium churn. Optional secret-store adapter only; exact use/distribution rights unresolved. Medium migration cost for identities, policies, and secret paths. |
| Redis | [8.12.1 license](https://github.com/redis/redis/blob/8.12.1/LICENSE.txt) offers RSALv2, SSPLv1, or AGPLv3. Active C service, low abandonment and medium churn. Explicitly unnecessary for core MVP; do not add it implicitly via an optional platform without review. |
| Kubernetes | [v1.37.3 Apache-2.0 license](https://github.com/kubernetes/kubernetes/blob/v1.37.3/LICENSE). Active Go project, low abandonment and medium/high operational churn. Explicitly outside the required MVP footprint. High operational replacement/migration work; no cluster selected. |
| Docker Compose | [v5.8.1 Apache-2.0 license](https://github.com/docker/compose/blob/v5.8.1/LICENSE). Active Go tool, low abandonment and medium churn. Evaluate as local deployment tooling; Docker Engine, Desktop, base images, and runtime isolation have independent terms and controls. |
| Git | [COPYING at reviewed commit](https://github.com/git/git/blob/566b6997dd4710b625c0882cf10a7443bf52d183/COPYING) contains GPLv2 licensing text; stable tag refs include v2.56.1. Active C tool, low abandonment and low/medium churn. Use a constrained external tool or separately evaluated library; do not execute source repository hooks or credentials. Exact packaged binary notices remain open. |
| Python, TypeScript, JavaScript, C, Rust, Go, Java/Kotlin | Languages identify implementation ecosystems. Python interpreter, Node/toolchain, native compiler, and OS binaries require separate build manifests; this report has not selected all such artifacts. |
| Linux, WASM, microVMs, LSP, BM25 | OS family, execution technologies, protocol, and ranking algorithm respectively. None names a selected sandbox, language server, or BM25 package. Concrete choices remain separate gates. |
| JSON Schema, OpenAPI, MCP, SQL, OAuth, S3, STIX/TAXII, OCSF, ECS, syslog, Parquet, JSONL, YAML | Protocols, schemas, or formats. Specific parser libraries, generated schema artifacts, and source connector implementations are not implicitly approved. Schema licenses and notices must be checked if redistributed. |
| GitHub, Google Drive, Microsoft Graph/SharePoint, Splunk, Microsoft Sentinel, KMS | External source or managed-service integrations. These are not OSS runtime candidates. No connector support or live connection was verified. |
| Redis, Cassandra, Qdrant, Garage, Pulsar, RabbitMQ and other platform services | Any service pulled in by a platform or optional graph deployment needs a separate image/license/security/operations manifest. Transitive platform infrastructure is not accepted through the top-level platform license. |
| Component kit, reranker, embedding model, local model, SQL parser, secret encryption library, sandbox implementation | The PRDs leave exact artifacts unnamed. All require separate alternatives, asset licenses, compatibility, and security decisions before use. |

Additional repository activity and exact inspected refs for these named infrastructure projects are in evidence.json. Security advisory mapping and complete transitive review for deferred infrastructure were not completed, and no infrastructure was deployed.

## Unresolved Phase 0 gates

| Gate | Why still open | Completion evidence required |
|---|---|---|
| Exact artifact selection | Research tags are observations, not installed pins. Some tag metadata does not match a package-version field. | Registry artifact metadata, release-to-source mapping, hashes, signatures/attestations where available, and a documented accepted version set. |
| Python 3.12 and native compatibility | Requires-Python ranges do not prove wheels, imports, system libraries, or compatible transitive constraints. RAGFlow's observed range excludes 3.12. | Frozen resolution and clean installs on the supported Linux/CPU matrix, import checks, adapter contract tests, and recorded wheel/source-build choices. |
| Conflicting resolver constraints | singer-python declares jsonschema 2.x while DSPy declares jsonschema >=4.0.0. Other optional extras may add incompatible packages. | Separate connector environments or an alternative implementation, plus a solver result for each supported extra combination. |
| Top-level license acceptance | Product license and commercial redistribution constraints are not yet approved. LGPL, AGPL/SSPL alternatives, Elastic License 2.0, and BSL choices need exact-use decisions. | Owner/legal acceptance, distribution plan, attribution/source obligations, and approved ADRs. |
| Transitive licenses, models, and SBOM | No complete application, frontend, container, model, interpreter, or connector closure exists. | Machine-readable SBOM, notices, model/asset license inventory, and reviewed exceptions for exact shipped artifacts. |
| Vulnerability and configuration closure | Advisory examples are not a scan; patch versions may require explicit configuration. | Dependency/image scans at the locked versions, affected-range mapping, reachable-risk triage, and security regression tests. No unapproved critical/high suppression. |
| Maintenance census | Samples are capped and author identity is not maintainer authority. Issue responsiveness was not measured. | Classified 90/180-day changes, unique active maintainers, issue/PR response sample, bus-factor and archived-project review, with evidence-based stable-project exceptions. |
| Platform bake-off | No RAGFlow, TrustGraph, or custom implementation was installed or measured. | Identical corpus/permissions/models/budgets, required security/export gates, weighted results, resource measurements, and an adopt/build ADR. |
| DSPy RLM safety | Source inspection identifies hooks, not demonstrated interception or isolation. | Root/nested/batched/retry dispatch accounting, cancellation, hard resource limits, no ambient authority, and cross-tenant interpreter/cache tests. |
| Workflow runtime | Library durability and a custom design both need restart and approval semantics proof. | Same fault-injection fixtures for LangGraph and a narrow DAG prototype, including checkpoint export/migration and authorization rechecks. |
| Graph backend | Graphiti does not select or relicense its database. Kuzu is archived; Relate and chosen Neo4j/FalkorDB artifacts are not fully reviewed. | Separate backend ADR, exact license/security review, tenant/deletion/as-of/export tests, and a migration rehearsal. |
| Connector-specific coverage | No individual Airbyte connector or Singer tap was chosen or tested. Protocol state does not establish deletes, ACLs, or current authorization. | Per-connector manifests, maintenance/license checks, replay/quarantine/delete/revocation tests, and fixture-only credential handling. |
| Replacement and export | Relative cost estimates are architectural judgments. No swap or restore was executed. | Canonical export/import fixtures, alternative-adapter contract tests, restore drill, and measured migration effort. |

No Phase 0 implementation gate is marked passed by this research alone. The next task is an exact-artifact compatibility and security spike for the minimal core set, followed by the controlled platform and workflow bake-offs. Optional graph and broad connector platforms can remain deferred without preventing the thin baseline evaluation.

## Verification record

Completed read-only operations: read AGENTS.md and both PRDs; retrieve primary GitHub metadata, licenses, manifests, releases, tag refs, bounded activity, implementation source, security policies, advisories, and official persistence/support documentation. Used pstack technical-writing guidance for plain prose.

Created only /tmp/raggard-phase0/dependencies/research.md and evidence.json. A local Python check parsed evidence.json and asserted that all 27 candidate sections exist: passed, zero missing sections, 42 repository records including the React redirect record. No installs, upgrades, production edits, external writes, or runtime tests occurred. Research evidence supports recommendations and identifies blocked pins; it does not implement FR, RIH, SCN, WF, or GOV behavior.

