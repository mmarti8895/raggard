# Task 3.2 W1 synthetic impersonation diagnostic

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

1. Reproduce the recorded denial offline and verify checkpoints before edits. This diagnostic takes an explicit synthetic completion flag and an array of synthetic privilege rows. It returns a single integer outside the existing gate's code range.
2. The lead owns integration, test fixtures and evidence. A design reviewer checks boundary assumptions. An implementation delegate returns text only. Security and regression reviewers have no write scope.
3. Keep all earlier helpers, the authorization decision, and the approved report byte-for-byte unchanged. Add a standalone diagnostic and tests under nexus/tests. No guest adapter, native reader, launcher or new report field.
4. Use the existing privilege row validation. Test the new observation separately and cross all outcomes with the live gate logic using fake inputs and a counting callback.

Review 1. Presence means the exact privilege was listed, even when disabled. Require an explicitly complete, nonempty and well-formed input before reporting absence. Treat partial results, duplicates and malformed data as unknown.

Review 2. Preserve the separate home and primary assignment refusals. Check exact original report serialization and a positive control to prove that the counting callback would detect an extra export.

Integration note. Initial reuse of the gate parser exposed a strict-mode dependency. The final helper independently checks the synthetic row grammar. The tests continue to use the unchanged gate and compare its output with the prior baseline. No worker wrote to the checkout. See [verification](verification.md).
