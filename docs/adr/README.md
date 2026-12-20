# Architecture decision records

All records are proposed. The user has requested an architecture approval gate. No record is silently accepted by creating it.

| Record | Decision |
|---|---|
| [0001](0001-scope-and-naming.md) | Raggard naming and combined requirement scope |
| [0002](0002-module-boundaries.md) | Deep modular monolith and design comparison |
| [0003](0003-authority-and-context.md) | Current authority, immutable context and derived-data lineage |
| [0004](0004-budget-and-approval-clocks.md) | Atomic budgets and explicit approval clock decision |
| [0005](0005-isolation-and-secrets.md) | Connector/recursive isolation and secret boundaries |
| [0006](0006-persistence-and-recovery.md) | Canonical identities, durable publication and recovery |
| [0007](0007-adoption-and-runtime.md) | Conditional platform/dependency/runtime adoption |
| [0008](0008-postgresql-local-evaluation.md) | Authorized local PostgreSQL installation and proposed qualification baseline |
| [0009](0009-postgresql-only.md) | PostgreSQL-only storage evaluation and exclusion of sqlite-vec |
| [0010](0010-async-hnsw.md) | Preferred asynchronous pgvector index for evaluation |
| [0011](0011-nexus-syntax-evaluation.md) | JavaScript and Python syntax parsers for local Nexus navigation |
| [0012](0012-nexus-local-embeddings.md) | Pinned local embeddings for Nexus repository search evaluation |
| [0013](0013-local-workspace-evaluation.md) | Proposed local workspace evaluation and unchanged production gates |
| [0014](0014-phase-zero-tracks.md) | Parallel development, qualification and release |
| [0015](0015-phase-zero-qualification.md) | Local contracts, distribution and qualification decisions |

An accepted record must contain approver, timestamp, exact artifact digest and scope. A replacement record supersedes a prior decision with linked rationale. Security controls cannot be weakened through task convenience or upstream defaults.
