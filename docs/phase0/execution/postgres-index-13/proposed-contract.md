# RG-P0-PG-INDEX-13 proposed bounded index contract

Status: proposal for independent review; preparation only, not permission to execute or evidence of runtime compatibility. Parent: RG-P0-DEPS / OpenSpec 3.3. Requirements: CORE-009, CORE-011, CORE-012, HUB-024, FR-04, FR-08. Prerequisite Namespace12 is complete according to the lead's current report; this assessor did not rerun it.

## Concrete candidate and baseline

Keep the selected upstream pgvector v0.8.7. The retained authenticated PGDG index contains `postgresql-16-pgvector` `0.8.7-2.pgdg24.04+1` amd64. This packaging revision is proposed explicitly; it does not substitute a newer upstream version. Keep PostgreSQL server/client/libpq `16.16-1.pgdg24.04+1`, selected `langgraph-checkpoint-postgres` 3.1.3, and the exact Namespace11/12 38-wheel closure. Preserve original native and Python roots, manifests, successful receipts and existing qualifiers.

Before any new native execution, a separate bounded artifact step must authenticate the exact archive, inspect package control/data members without maintainer scripts, retain notices, inspect native dependencies and package declarations, and produce a reviewed independent extension profile. The profile must account for every added file/link and the extension's actual `$libdir` and extension-script lookup paths. An added extension cannot be injected into an existing exact-tree profile or exempted from verification. A separate disposable combined prefix is a proposed implementation option, subject to review; its relocation behavior remains unverified.

## Minimum behavioral scope after prerequisite review

Use one bounded owned local PostgreSQL cluster with private Unix socket, TCP disabled, JIT disabled, synthetic data only, fixed deadlines, and owned cleanup. Reuse the reviewed clean host-interpreter entry and verify all native/Python/profile inputs before candidate activation. Observe server/libpq version 160016 and loaded extension version 0.8.7; independently record the actual loaded extension path. Startup/interruption children must use the same verified entry. No model/provider/network calls or paid spending.

Use the public `PostgresStore` and `AsyncPostgresStore` setup paths in separate owned SQL schemas. Supply a fixed local embedding function, three dimensions, and three small distinct records. Test the four combinations sync/async × flat/hnsw, with the same synthetic input. Flat cases require vector-table setup without an ANN index; HNSW cases provide a positive extension/setup control and require the expected catalog access method. For successful setup, store the three records and query a known unique closest record. This is functional evidence, not recall or performance benchmarking. The public adapter call signatures and exact configuration must be frozen from the selected source before writing tests.

The async-flat setup is a known adverse hypothesis, not a success expectation to fabricate: selected source currently omits migration-condition handling and reaches rejection of `flat`. Preserve and classify the actual result, including whether it occurs at the predicted migration. If observed, record the dependency finding and its effect on supported index modes; do not patch vendor code, change versions, mark functional acceptance, or waive the requirement. An unexpected result requires investigation against the frozen source and artifacts. Other unexpected failures also stop acceptance.

Add fail-closed prerequisite tests for missing/wrong extension archive/profile/member hashes and wrong loaded extension identity before a live run. Execute the bounded cases only after independent review of fixture, expected classifications, profile and containment; record ordinary and SIGTERM/SIGINT cleanup results. Reuse existing Namespace12 and driver/pool evidence for unchanged behavior, with targeted regression if implementation touches shared guards.

## Non-goals and acceptance boundaries

No dependency upgrade, source build, system installation, service registration, production deployment, privileged/real credentials, RLS/auth/TLS acceptance, provider calls, full-text quality claim, reference benchmark, or production gate change. This preparation unit completes only when source correspondence, concrete candidate identity, proposed cases and remaining prerequisites receive independent review. Runtime extension acceptance and OpenSpec 3.3 completion require later observed evidence and disposition of findings.
