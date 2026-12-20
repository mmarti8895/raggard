## Execution rules

Use the [Poteto execution guide](execution.md) for prerequisites, deliverables and verification by task ID. Preserve historical observations and the existing acceptance rules. The [runnable Nexus change](../archive/2026-12-19-nexus-workspace/tasks.md) has separate tests and grants no dependency approval.

Every item inherits CORE-009, CORE-011, CORE-012 and HUB-024. Record owned files, prerequisites, acceptance checks, exact commands, outcomes and independent review in repository evidence. Split newly discovered work into bounded tasks before implementation. Do not check an acceptance item merely because a blocker report was written.

Task 1.1 precedes all other work. Sections 2 through 5 can proceed independently where their own prerequisites permit. Section 6 requires all qualification gaps to be resolved or explicitly accepted under existing policy. Read the design's recovery and verification instructions before execution.

## 1. Recover the verified baseline

- [x] 1.1 Reconcile the current Git state, architecture approval, canonical RG-P0-DEPS record and resume-05 source/evidence hashes. Record preserved historical results, later intentional edits and missing temporary inputs without rerunning unchanged experiments.

## 2. Close exact artifact and advisory gaps

- [x] 2.1 Produce the remaining asset coverage matrix from existing inventories. Identify exact native, vendored, runtime, model and image artifacts, missing inputs and bounded follow-up ownership. Preserve the reviewed 71-component Python SBOM as partial coverage.
- [x] 2.2 Resolve the retained PostgreSQL server's CVE-2026-6460 disposition using authoritative exact-version evidence or reviewed fix-to-binary provenance. Leave this item pending if that evidence remains unavailable. Do not upgrade or choose a replacement implicitly.
- [x] 2.3 Superseded by [ADR 0009](../../../docs/adr/0009-postgresql-only.md). Verify PostgreSQL-only selection by excluding the SQLite adapter, aiosqlite and sqlite-vec from the active evaluation lock. Preserve the independent license review, source correspondence and redistribution hold without accepting the wheel. [Exclusion evidence](../../../docs/phase0/execution/postgres-only-27/REPORT.md).
- [ ] 2.4 Resolve the selected native-library notice and advisory gaps from the matrix, including unsupported derivative builds and missing optional LLVM identity where applicable. Keep binary applicability, source conflicts and unmeasured runtime linkage explicit.
- [ ] 2.5 For candidate runtime, model and image assets identified in 2.1, complete their exact license, notice, SBOM and advisory evidence before 5.1 freezes the selection. Record additional bounded tasks for any uncovered asset before claiming closure.

## 3. Complete security and compatibility evidence

- [ ] 3.1 Review the remaining DiskCache caller-reachability and containment gaps against the recorded host rejection. Define an executable, permitted qualification scope without retrying blocked work through another tool. Retain disabled caching and recursion while unresolved.
- [ ] 3.2 After the required execution environment is available, verify the accepted worker isolation and resource controls with permitted and denied behavioral cases, independent review and cleanup evidence. Leave this item pending if a required control cannot be satisfied.
- [x] 3.3 Verify the remaining PostgreSQL driver, pool and index contracts against pinned inputs. Reuse valid namespace, reset, cancellation and preparation receipts. Preserve all five index cases under ADR 0010. Define reviewed fixtures for scoped role reuse, authentication, encrypted transport and checkpoint recovery. Record each result, finding, resolution and regression before acceptance.
- [ ] 3.4 Reconcile MCP audience verification, DSPy provenance, Singer/jsonschema compatibility, LangGraph checkpoint versions and Graphiti isolation against prior evidence. Retain passing checks, isolate unresolved selected paths, and verify only the missing or changed cases before acceptance.

## 4. Complete dependency governance

- [x] 4.1 Update the selected candidates' maintenance and issue-response evidence using dated primary sources. Record abandonment and migration risks separately from popularity or commit counts.
- [ ] 4.2 Verify outstanding replacement and portability contracts for the selected dependencies using bounded synthetic fixtures. Document failures and migration costs before the acceptance review.

## 5. Resolve evaluation inputs and owner prerequisites

- [ ] 5.1 Freeze permitted model, embedding, runtime and common-corpus identities only after their artifact and policy checks. Obtain actual Raggard billing confirmation before any new sign-in or model prompt. Keep paid evaluation at $0 and reconcile the stopped, revoked OAuth attempt before defining the next test.
- [ ] 5.2 Record a qualifying reference host and approved connection method, or an explicitly approved protocol revision. Keep all current-host measurements labeled local development evidence.
- [x] 5.3 Record the admin budget UI and stored/transmitted-data encryption intake against existing requirements. Identify the reviewed contract or approval work needed before production without editing approved requirements silently.

## 6. Review and persist acceptance

- [ ] 6.1 Obtain independent review of complete selected-artifact coverage, security dispositions, licenses, compatibility and replacement evidence. Resolve findings and run the affected regression checks. Keep this item pending while any required acceptance evidence remains missing.
- [ ] 6.2 Update the canonical backlog, STATUS, traceability and decision trail with exact results and review evidence. Reconcile this checklist, validate OpenSpec and planning consistency, and report whether RG-P0-DEPS acceptance actually passes. Do not start downstream tasks or open RG-GATE-IMPLEMENT on artifact completeness alone.

## 7. Independent preparation under ADR 0015

These steps follow 1.1 and 2.1. Use the inherited requirements above. Keep sections 2 through 6 open until their original criteria pass.

- [x] 7.1 Prepare the Compose distribution candidate and inventory exact available inputs for 2.4 and 2.5, with configuration checks and a list of missing artifacts.
- [x] 7.2 Prepare and independently review the disposable Linux VM plan for 3.2. Require measured readiness before any execution.
- [x] 7.3 Exercise the 4.2 versioned handoff and test rollback, replay, access and budget outcomes in isolation.
- [x] 7.4 Generate a synthetic review package and verify automated grading, disjoint families and human review instructions for 5.1.
- [x] 7.5 Independently review the alternative local measurement protocol for 5.2 while keeping reference thresholds unchanged.

- [x] 7.6 After 7.1, verify the 25 pinned compressed image layers without execution. Record Debian package identities and inventory limitations for 2.5.
