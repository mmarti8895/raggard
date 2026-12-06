# Threat model index and disposition

[Analysis](analysis.md) preserves the independent security specialist's 42 threat cases and 15 contract observations. It is a design assessment, not a penetration-test report. Read it with [SECURITY.md](../../SECURITY.md), the [contracts](../contracts/README.md) and [acceptance matrix](../traceability/RTM.md).

| Observation | Disposition in proposed documents |
|---|---|
| C01 ACL freshness | SECURITY defines observed revision/time/expiry, remote observation lag and fail-closed behavior. Connector contract forbids indefinite cached grants. |
| C02 Browser policy | Interface and SECURITY contracts add CSRF/origin/CORS, secure sessions, safe rendering and SSE rechecks. |
| C03 OAuth/rotation | Connector and SECURITY contracts bind authorization attempts and serialize credential revisions. |
| C04 Restore revocation | Database and SECURITY require independent newer revocation reconciliation; otherwise remain closed. |
| C05 Sandbox | ADR0005 and SECURITY retain disabled RLM until actual OS boundary/profile evidence. Empirical gate remains open. |
| C06 Finite limits | SECURITY requires validated finite operator profiles; representative values are a pre-enablement task. |
| C07 Audit durability | Database and SECURITY define transactional mutation audit, disclosure admission and bounded denial handling. |
| C08 Plugin trust | Connector signature/trust-root revocation and separate constrained process are explicit. |
| C09 Pause | Connector pause stops sync; ACL/freshness still govern reads; retirement denies reads. |
| C10 Source selection | Proposed v1 requires explicit nonempty source_ids; omitted/empty input rejects. No implicit global selection. |
| C11 Approval clock | ADR0004 and all contracts preserve literal deadline until proposed active-time semantics receive approval. |
| C12 Paid request idempotency | Interface contract classifies query/run acceptance as durable operations with scoped replay receipts. |
| C13 Database view/role behavior | Real pinned-backend integration evidence remains mandatory; prose is not proof. |
| C14 Derived lineage | Context/evidence contracts require dependency closure or whole-result withholding. Every adapter must prove it. |
| C15 Compatibility/security | Contract index distinguishes current security denial from schema version compatibility and requires explicit emergency release handling. |

Controls still need their runtime tests. These dispositions close planning ambiguity only. The backlog and threat test catalog retain the implementation obligations. The independent final engineering review checks the integrated documents.
