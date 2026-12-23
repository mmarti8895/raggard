# Task 3.2 W1 read-only guest measurement

- [x] 1. `how` over the affected subsystem.
- [x] 2. `architect` for parallel design exploration.
- [x] 3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - [x] **Blocking first steps.** Gates run before fan-out.
   - [x] **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - [x] **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - [x] **Smallest safe decomposition.** If one worker is best, name why.
- [x] 4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
- [x] 5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
- [ ] 6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
  skip: no commits, stacking or rebase authorized.
- [ ] 7. If the design is contested, `interrogate` before shipping.
  skip: no contested shipping decision, architecture disposition is review only.
- [ ] 8. Run **Opening a PR**.
  skip: no publication authorized.

## Plan and ownership

1. Recover the 143 confirmed inputs from repository and archive. Apply the narrow live diagnostic handoff. Retain the previous timing and disposal controls. Never reuse a previous guest approval.
2. The lead owns the synthetic tests, guest diagnostic, integration, host supervision and evidence. A delegate returns host validation logic as text. Reviewers independently assess security, architecture and regression before guest use.
3. Keep every earlier helper and approved input byte-identical. Use a separate fixed nine-integer diagnostic record. No authorization, launcher, networking or export behavior.
4. Test the denial and malformed paths before integration. Check the exact compact operator offline. Run the one permitted diagnostic after review and repeat the eligible regressions.

Review 1. Require a verified identity and mapping before reading anything about privileges or unexpected entries. Stop on incomplete inspection. Read only root-level metadata without following links. Both historical blockers remain independently binding.

Review 2. Keep the fresh marker separate from identity. Parse only the length-limited observation after disposal. Recheck file identity and external cleanup. Treat a valid diagnostic as an observation only. Preserve the 20/10/5 second limits and one-attempt budget.

## Disposition

The lead integrated the delegate's validator in the shared tree. Reviewers had read-only roles. The single live diagnostic returned two blocking observations. Its scope ends at measurement. W1, Task 3.2 and Task 3.3 remain open. See [verification](verification.md).
