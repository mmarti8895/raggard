# ADR 0002. Deep modules with a common broker

Status: proposed. Sources: core sections 4, 5 and 12; companion sections 3, 5 and 6.

Two independent sketches compared deep domain services against a compiled execution-plan interpreter. A fresh blinded reviewer scored six dimensions from zero to five. Candidate A scored 27/30. Candidate B scored 25/30. These scores assess design completeness only. Both are preserved under `docs/phase0/candidates`.

Choose A as the custom-core base. It assigns resource publication, node publication, workflow checkpoints, authorization and budgets to explicit transaction owners. Its public operations hide coordination without imposing a new general execution language. The lead agrees with the blinded result.

Incorporate B's explicit ordering of revocation checks, conservative source-dependency union for transformed output, and publication/import hardening tied to content/test/policy/binding hashes. Reject B's universal typed instruction language as a prerequisite. Immutable run snapshots and typed DAG mappings deliver the required reproducibility without committing to another interpreter schema.

Rejected alternatives include microservices, global mutable prompts, public platform SDK types and multiple overlapping agent frameworks. We accept a serialized root-budget transaction and repeated live policy checks for correctness at the stated single-node load. Measure contention before optimizing.

Verification remains specification-level until implementation. Required tests cover concurrent revocation, provider ambiguity, package mutation after test, generic hash invariance and fenced checkpoint recovery. The platform bake-off may replace internal mechanisms while preserving contracts.
