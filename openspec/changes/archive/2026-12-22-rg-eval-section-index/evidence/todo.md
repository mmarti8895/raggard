# Local section indexing

- [x] 1. `how` over the affected subsystem.
- [x] 2. `architect` for parallel design exploration.
- [x] 3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
- [x] 4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
- [x] 5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
- [ ] 6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
  skip: no commits or rebase authorized.
- [ ] 7. If the design is contested, `interrogate` before shipping.
  skip: no contested shipping decision.
- [ ] 8. Run **Opening a PR**.
  skip: publication is outside approval.

## Implementation plan

1. A and B. Reproduce with real Git. Reuse source sections with absolute UTF-16 offsets and a separate private human summary. Keep version 1 and JSON stable.
2. C through E. Globally rank bounded groups, verify only candidate offsets from pinned text, enforce complete snapshot limits, cover denial and refresh.
3. F and G. Run the same synthetic pin through local transports, inspect browser evidence and rerun the complete gates.

Review 1. The whole-file rejection occurs at ingestion, ranking and verification. Changing only one would leave an unusable catalog. Keep semantic and explicit-ID selection separate.

Review 2. Preserve short-file behavior and tie order, reject excess including reused offsets before publication and keep deadlines and denial tests. No new persistence.

Throughput. Verify hashes and reproduce first. Independent read-only architecture, parity drafting and reviews can overlap. The lead serializes all edits, owns shared files and runs the integrated suites. One writer keeps the index and query changes together.

The lead integrated the parity worker's draft and owned the application edits. Independent architecture, security, regression and UX reviewers assessed the resulting work. Windows and native Unix checks passed. The separate preview checkout was moved to the Recycle Bin and its original path was confirmed absent. See [results](results.md).
