# ADR 0007. Evidence-gated adoption and runtime choice

Status: proposed; final platform, dependency pins and product license unresolved. Sources: core section 5 and companion section 10.

Evaluate RAGFlow, TrustGraph and a thin PostgreSQL/DSPy contender with identical snapshots, permissions, models and total budgets. Apply the PRD weights and hard gates. Do not assign measured scores from documentation. If no platform passes, own the thin core and adopt maintained parsing, protocol, database and model libraries behind contracts.

DSPy provides a candidate recursive reasoning mechanism. Its tools, model calls and interpreter must all route through Raggard scope, budgets and isolation. LangGraph offers durable graph execution but adds checkpoint/state semantics and security obligations. Compare it with the simple persisted DAG before importing it. Haystack/LlamaIndex/LightRAG and original RLM remain alternatives/reference candidates, not simultaneous production runtimes.

Separate service integration can isolate RAGFlow's observed Python 3.13 requirement from the proposed Python 3.12 core. Graphiti remains optional and its graph backend has independent license/maintenance obligations. Airbyte's observed root Elastic License 2.0 requires explicit distribution review; do not label the entire platform permissive OSS. Reference servers without authentication cannot be deployed as trusted product APIs.

Exact artifact license, transitive licenses, current advisories, maintenance evidence, reproducible lock/build and compatibility tests must precede adoption. A public repository's popularity does not prove abandonment risk or security. The research dossier records observed releases, checks and unresolved facts. No dependencies were installed or locked in this planning run.

Rejected alternatives are blind reuse of PRD version claims, importing every candidate and declaring a component safe because it has no listed advisory. Next gate is the isolated evaluation lab and dependency acceptance matrix, followed by explicit production implementation authorization.
