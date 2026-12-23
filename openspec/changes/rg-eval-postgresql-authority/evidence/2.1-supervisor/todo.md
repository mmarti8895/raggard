# Task 2.1 supervisor investigation

- [x] 1. `how` over the affected subsystem.
- [x] 2. `architect` for parallel design exploration.
- [x] 3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
- [ ] 4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
- [x] 5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
- [ ] 6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
- [ ] 7. If the design is contested, `interrogate` before shipping.
- [ ] 8. Run **Opening a PR**.

- Step 4 skip: Approved task requires read-only native reviewers. The lead owns the two coupled Python files and the evidence directory.
- Step 6 skip: Git history operations excluded.
- Step 7 skip: No contested ship decision.
- Step 8 skip: No publication.

## Throughput checkpoint

- [x] Verify approved plan, previous 327 and 299 inputs, source candidate, report and 219-entry disposable recovery before edits.
- [x] Separate WSL read-only checks from independent repository security and regression review.
- [x] Serialize the private supervisor and matching tests. Preserve the old bytes through a reversible patch.
- [x] Keep the synthetic state to one root reservation per owner, with a post-disposal proof and exact inventory check.

Review 1 established that existing verification utilities cannot supply authenticated current identity or trusted storage. Review 2 identified a false success with replayed disposal proof and a race across reconstructed supervisors. Work stays within the approved private seam. External identity, storage and staging decisions remain outside this checkpoint.

The offline interface and missing-channel refusal were verified. See [results](results.md) for the outstanding independent Q evidence.
