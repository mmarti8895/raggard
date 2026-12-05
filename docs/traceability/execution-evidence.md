# Execution evidence by requirement

This ledger supplements the generated RTM and canonical requirements records. No product acceptance status changes from `specified_not_implemented`. Partial upstream experiments do not fulfill integrated product requirements.

| Requirement | Task | Evidence contributed | Acceptance remaining |
|---|---|---|---|
| CORE-009 | RG-P0-DEPS | Exact Python resolution; 71 selected wheel hashes/WHEEL/RECORD; 86 embedded license/notice files; exact sqlite-vec source-license correspondence; maintenance records | Distribution/license approval, native/vendored/model/image closure and complete maintenance/replacement review |
| CORE-011 | RG-P0-DEPS | Corrected store candidates; SQLite and PostgreSQL paired 128-case matrices; MCP audience controls; seven DSPy cache/serializer scenarios; 71-package install and consistency check | Full SBOM/scans, remaining DiskCache paths, PostgreSQL pool/index/integration, OS sandbox and deployed authorization qualification |
| CORE-012 | RG-P0-DEPS | Unapproved licenses and graph/backend choices remain explicit; no product license or graph adoption inferred | Owner product-license decision, graph-off/default behavior and separately approved backend license/deployment tests |
| HUB-024 | RG-P0-DEPS | Primary source comparisons and unresolved security/license/compatibility findings explicitly retained | Evidence accepted for every selected connector/runtime/platform artifact; no weak-scope adapter approval |
| CORE-010, FR-15, GOV-02 | RG-P0-PLATFORM (prerequisite research only) | RAGFlow and TrustGraph immutable image/source identities; TrustGraph historical templates recovered and EOL recorded | Frozen common fixtures, qualified host/provider, actual comparative measurements and gated adoption decision |
| FR-10, CORE-015, CORE-016, CORE-017 | RG-P0-OAUTH-03 (prerequisite readiness only) | Owner-selected subscription OAuth route; public OIDC discovery HTTP 200; two independent designs and fresh review; current-session browser failures | Reviewed evaluator and security tests, real consent/identity/grants, subscription-only billing, exact model and usage evidence; provider output-cap test deferred for evaluation only |

Primary evidence: [execution report](../phase0/dependency-results/REPORT.md), [SQLite results](../phase0/dependency-results/store-tests/evidence.json), [MCP results](../phase0/dependency-results/mcp-tests/evidence.json), [declared Python inventory](../phase0/dependency-results/resolution/resolved-inventory.json). Follow [task status](../../tasks/STATUS.md) for the next executable gate. No FR/WF runtime behavior is credited from dependency-only tests.

The [continuation report](../phase0/execution/resume-02/REPORT.md), [PostgreSQL results](../phase0/dependency-results/postgres-tests/evidence.json), [cache results](../phase0/dependency-results/dspy-cache/run-05/evidence.json) and [wheel inventory](../phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json) extend this ledger. Review fixes strengthen evidence tooling only; they do not change upstream dependencies or approved requirements.

The [owner-decision intake](../phase0/execution/resume-02/owner-decisions.md) records OpenAI API access, the $0 evaluation cap, admin-configurable spending and data encryption at rest/in transit. The last two directions require explicit contract/ADR and acceptance specification before production; they are not silently inserted into the preserved PRDs or counted as implemented requirements.

The subsequent [OAuth readiness report](../phase0/execution/oauth-03/REPORT.md) preserves the owner's ChatGPT Pro direction. No credential, account-model or inference test has run. This supplemental task record leaves the approved 42-task graph and all 170 product acceptance states unchanged.

[RG-P0-OAUTH-04](../phase0/execution/oauth-04/REPORT.md) adds the reviewed evaluation CLI and memory guard, with 41 OAuth behavioral cases, seven memory cases and three independently reproduced/repaired defects. These controls qualify the bounded local evaluator only. Live owner consent, account grants/catalog, billing and inference remain pending; no production acceptance status changes.
