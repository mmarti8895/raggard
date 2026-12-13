# Approved PostgreSQL candidate profile

### Feature

**You own the design. Plan, review, verify.** Delegate implementation. Stay in the lead.

1. `how` over the affected subsystem.
2. `architect` for parallel design exploration. Skipping stays as `architect skipped: <reason>`. Do not fold the design decision silently into implementation.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a Codex subagent with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). Review its diff yourself. When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the blind judge guards the pick. When subagents are unavailable, follow the sequential fallback in `../references/codex-delegation.md`. Own the diff directly, run a separate review pass, and disclose that independent review did not run. When only concurrency capacity is exhausted, schedule additional waves as slots become available. Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR**.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner fans out internally after the blocking phase. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.

## Throughput checkpoint

- [x] Blocking first steps. Recover state and owner approval. Review concrete loader contract before implementation.
- [x] Independent workstreams. Read-only loader design and security perspectives run in parallel.
- [x] Shared mutable state. Lead writes contract/evidence before and after the sole code writer. No concurrent repository writers.
- [x] Smallest safe decomposition. One worker owns the coupled runner, candidate tests, interruption path and README.

## Architect

- [x] Ground. Trace verification, activation, child launch and interruption paths.
- [x] Sketch. Compare absolute verified loading and verified re-execution.
- [x] Agree. Apply owner-approved correction direction without another permission gate.
- [ ] Implement. Behavioral red/green, independent review, targeted and live verification.
- [ ] Scrap. Only if observed behavior invalidates the design.

## Arena

- [x] Frame. Compare startup safety, bypass resistance, exact identity, lifecycle simplicity and behavioral verification.
- [x] Fan out. Two native specialists produce read-only alternatives.
- [x] Blind judge.
- [x] Pick.
- [x] Graft.
- [ ] Verify.

Feature step6 is skipped. No commits are needed for the local handoff. Step8 is skipped because no remote PR publication is authorized. Preserve the existing working tree.

## Observed stop

Boundary implementation, red/green checks and independent review completed. Live qualification failed setup in both stalled children at the unchanged3-second deadline. Verification remains partial. Scrap is not triggered without phase attribution. No source redesign or timeout adjustment is made. The next proposed diagnostic is in NEXT.md.
