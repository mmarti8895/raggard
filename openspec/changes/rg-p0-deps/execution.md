# Poteto execution guide for RG-P0-DEPS

Resume from the [Phase 0 register](../../../docs/phase0/PRODUCTION_READINESS.md). Check [remediation holds](../../../docs/phase0/SECURITY_REMEDIATION.md) before using the [verified inputs and commands](../../../docs/phase0/VERIFICATION_MATRIX.md) for 2.4, 2.5, 3.1, 3.4 and 4.2. Revisit the remaining external prerequisites only when inputs change.

Use `$poteto-mode $openspec-apply-change rg-p0-deps` with one task ID below. Read the [checklist](tasks.md) and linked prior evidence. Preserve completed cases. Write the missing behavioral oracle first, then make the smallest change that satisfies it. Record exact versions, checks, commands, failures, reviewer and evidence path. A blocked check stays open. Use synthetic inputs only.

First read the [latest qualification checkpoint](../../../docs/phase0/execution/qualification-followup.md) for the 15 active blockers. Reuse the [corrected native notice evidence](../../../docs/phase0/execution/native-38/REPORT.md), [image checks](../../../docs/phase0/execution/image-inventory/REPORT.md), [MCP session cases](../../../docs/phase0/execution/mcp-sessions/REPORT.md) and [competing PostgreSQL transactions](../../../docs/phase0/execution/recovery-multi/CONTENTION.md). Keep each parent unchecked until its remaining acceptance criteria pass.

The [local Nexus workspace](../../../nexus/README.md) is an executable consumer example. Passing its tests cannot qualify PostgreSQL, authorize a model, or complete a production backlog item.

| Task | First deliverable and dependency | Observable completion evidence |
|---|---|---|
| 2.4 | Use [publication signatures](../../../docs/phase0/execution/native-37/REPORT.md), [source files](../../../docs/phase0/execution/native-36/REPORT.md), [notices](../../../docs/phase0/execution/native-35/REPORT.md) and [runtime evidence](../../../docs/phase0/execution/native-34/REPORT.md). Preserve distinct host and temporary profiles. Pop is historical only. | Resolve outstanding binary dispositions, vendored build evidence and bundled redistribution obligations. No host changes or release authorized. |
| 2.5 | From 2.1, enumerate runtime, model and image bytes before selecting an inference environment. | Each selected digest has provenance, notices, SBOM and applicability review. Open a bounded task per uncovered asset. |
| 3.1 | Trace remaining DSPy cache callers from the retained host rejection. Define permitted isolation checks. | Reviewer identifies which paths remain reachable. Keep caching and recursion disabled. Never retry a denied operation using another tool. |
| 3.2 | After 3.1 and a permitted execution environment, test isolation with synthetic allowed and denied cases. | Independent review verifies limits, denial behavior and cleanup on success, failure and cancellation. |
| 3.3 | Retain [ADR 0010](../../../docs/adr/0010-async-hnsw.md), [Roles-38](../../../docs/phase0/execution/postgres-roles-38/REPORT.md) and [Checkpoint-39](../../../docs/phase0/execution/postgres-checkpoint-39/REPORT.md). Verify remaining authorization and define a separate authenticated transport fixture before network use. | Reproduce `python -B -m unittest evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases`. Prove missing identity denies access, scoped reuse clears state, recovery preserves ownership and transport enforces peer identity. Keep direct async flat excluded. |
| 3.4 | Compare the selected adapter versions to existing compatibility receipts. | Verify missing audience, provenance, schema, checkpoint and graph isolation cases. Keep optional paths separate. |
| 4.2 | Use synthetic documents, workflow state and checkpoints for each outstanding replacement contract. | Export into an independent representation and replay against the replacement. Compare scope, content and evidence. Record migration cost and failures. |
| 5.1 | After 2.5 and policy review, reconcile revoked OAuth and obtain owner billing confirmation. | Freeze permitted model, runtime, embedding and corpus digests. No sign-in or prompts before confirmation. Spend stays at zero. |
| 5.2 | Document a qualifying reference host and approved connection or an explicit protocol revision. | Compare the host to every benchmark prerequisite. Label development runs separately. |
| 6.1 | After the above checks, submit the whole selected artifact matrix for independent review. | Resolve findings with affected regressions. Include security, license and replacement results. |
| 6.2 | After 6.1 reconcile the task record, status, traceability and decisions. | Run `openspec validate rg-p0-deps --strict` and `python -I -B scripts/sandbox.py`. Report empirical gaps separately. |

## From evaluation to production

Follow [the canonical dependency graph](../../../tasks/backlog.yaml). RG-P0-PLATFORM and RG-P0-RUNTIME depend on RG-P0-DEPS. RG-GATE-IMPLEMENT also requires those decisions and architecture approval. Preserve the owner decision at that gate.

Once authorized, begin with RG-P0-FOUNDATION. Keep the first integration test focused on one authorized source, one question and one cited response. Test the same operation with a denied principal. Implement the database, authority, budget, source and evidence prerequisites in backlog order. Use the approved gateway for inference. Connect the workspace only through the reviewed interface contract. RG-P0-UI depends on nodes and connectors. RG-P0-WORKFLOW depends on nodes and memory. Require server-side execution IDs, scope, provenance and actual usage before displaying production telemetry. Retain keyboard, mobile and isolation regressions through acceptance.
