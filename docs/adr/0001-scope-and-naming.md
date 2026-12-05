# ADR 0001. Naming and combined release scope

Status: proposed. Sources: both PRDs and AGENTS.md. Decision owner: architecture approver.

Use Raggard in prose and `raggard` in the Python package, CLI, example paths and manifest namespace. Preserve functional text and requirement IDs. The source manifest records original hashes and hashes after the exact naming-only transformation. No existing production API or package is present, so no speculative legacy alias is introduced. If a real legacy consumer appears, require an explicit import/migration decision.

Resolve the apparent scope conflicts as follows.

| Issue | Resolution |
|---|---|
| Core has no UI; companion requires one | Headless core remains valid. Combined companion P0 includes a thin management UI. |
| Core parser optional; companion PDF P0 | PDF capability is required in combined P0. Docling remains a replaceable parser choice. DOCX stays optional. |
| Temporal memory P1; scoped memory P0 | Enforce namespaces, retention and default disabled writes in P0. Temporal history/graph remains P1. |
| Full export P1; companion and platform portability require export | P0 includes package/config/required metadata JSONL and backup restore. Full normalized/graph Parquet export remains FR-16 P1. Platform adoption still needs exportable metadata. |
| Degraded appears beside lifecycle while health is separate | Treat degraded as health. Draft/validating/ready/active/paused/retired governs permission and publication. |
| Rich companion failure states versus six core statuses | Keep core status enum. Add separate reason_code and durable lifecycle fields. |
| Platform adoption versus ownership of engine components | Own behavior/contracts. Delegate internal mechanisms to a passing platform without duplicate orchestration. |

Rejected alternative: omit companion obligations or silently promote every P1 feature into P0. Both would change scope. Verification checks source hashes, complete RTM priorities and release profiles.
