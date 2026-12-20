# Raggard contract index

[ADR 0015](../adr/0015-phase-zero-qualification.md) authorizes local v1 qualification. [OpenAPI](v1.openapi.json) describes 47 candidate operations. [MCP](v1.mcp.json) covers the ten proposed non-administrative tools. [Internal schemas](v1.internal.json) include private scope and evidence metadata. Never serve them as client responses. The [typed registry](../../src/raggard/v1/operations.py) generates these artifacts. The [verification record](../../openspec/changes/rg-p0-foundation/qualification.md) distinguishes contract tests from runtime availability.

The domain owns identity, scope, evidence, budgets and execution records. REST, MCP, CLI and SDK adapters translate at the boundary. No DSPy, LangGraph, Graphiti, FastAPI or database objects appear in public domain signatures.

- [Domain and execution](domain.md) defines shared records, authority and operation boundaries.
- [Connectors](connectors.md) defines source integration and publication.
- [Context nodes](context-nodes.md) defines packages and context compilation.
- [Workflows](workflows.md) defines composition, retries and approvals.
- [Interfaces](interfaces.md) defines REST, MCP, SDK and CLI parity.
- [Database](database.md) defines tenant keys, storage ownership and transactions.

Contract versions use semantic versioning. Additive optional response fields are compatible within v1. Removing fields, changing meanings, tightening previously valid inputs or changing status semantics requires a major contract version and migration plan. Unknown input fields fail validation at security-sensitive boundaries. Clients ignore unknown non-security response fields. Node schemas use an approved, bounded JSON Schema subset with no remote references or executable extensions. Exact upstream library versions remain outside these contracts.

Every contract test runs against a deterministic fixture adapter and each adopted real adapter. Passing the fixture is necessary but never substitutes for the real backend test.

Current authorization denial, revocation and closing an exploitable acceptance path are not a promise to preserve unsafe access for compatibility. A security patch may tighten validation with explicit release notes, regression evidence and an emergency compatibility decision. It must not silently reinterpret a business field or hide a schema-breaking change. Record any required major-version migration separately.
