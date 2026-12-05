# Execution evidence by requirement

This ledger supplements the generated RTM and canonical requirements records. No product acceptance status changes from `specified_not_implemented`. Partial upstream experiments do not fulfill integrated product requirements.

| Requirement | Task | Evidence contributed | Acceptance remaining |
|---|---|---|---|
| CORE-009 | RG-P0-DEPS | Exact Python resolution, 11 artifact hashes, source correspondence, primary platform records | Complete dependency/license/native asset/model inventory and maintenance/replacement review |
| CORE-011 | RG-P0-DEPS | New store advisory detected; candidate floors corrected; actual SQLite red/green and MCP audience configuration controls | Full SBOM/scans, DiskCache reachability, PostgreSQL, OS sandbox and deployed authorization qualification |
| CORE-012 | RG-P0-DEPS | Hash locks, preserved initial and corrected candidates, exact metadata | Rebuild/replacement proof across enabled dependency boundaries, image/runtime-asset closure |
| HUB-024 | RG-P0-DEPS | Primary source comparisons and unresolved security/license/compatibility findings explicitly retained | Evidence accepted for every selected connector/runtime/platform artifact; no weak-scope adapter approval |
| CORE-010, FR-15, GOV-02 | RG-P0-PLATFORM (prerequisite research only) | RAGFlow and TrustGraph immutable image/source identities; TrustGraph historical templates recovered and EOL recorded | Frozen common fixtures, qualified host/provider, actual comparative measurements and gated adoption decision |

Primary evidence: [execution report](../phase0/dependency-results/REPORT.md), [SQLite results](../phase0/dependency-results/store-tests/evidence.json), [MCP results](../phase0/dependency-results/mcp-tests/evidence.json), [declared Python inventory](../phase0/dependency-results/resolution/resolved-inventory.json). Follow [task status](../../tasks/STATUS.md) for the next executable gate. No FR/WF runtime behavior is credited from dependency-only tests.
