# Offline preflight work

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

Steps 4, 6, 7 and 8
- skip: The reviewed tasks assign native reviewers read-only scopes. One integration owner writes the coupled harness and suite.
- skip: Git publication, branch operations and commits are excluded.
- skip: No contested design, shipment or release.
- skip: No PR.

## Throughput checkpoint

- [x] Blocking checks. Recovered the reviewed 10, 299, 281 and 219 inputs and verified the prerequisite report. Owner confirmation covers Q development with synthetic values only.
- [x] Independent work. Architecture review compared a pinned supervisor snapshot with local path walking. Security and regression review remain independent.
- [x] Shared state. The lead owns the harness, its tests and this evidence directory. Preserve the existing seals.
- [x] Smallest decomposition. First verify authority to inspect. Then verify a pinned observation, cleanup and expiry. No real staging or run approval.

Design review 1 chose a frozen approved input set bound to the existing authority decision. An ordinary script has no trusted channel. Local path checks alone cannot establish who approved the bytes. Review 2 separates trusted observations from test-only doubles and reserves cleanup time even after interruption. No loader or SQL change.

The matching surface for this scope is the synthetic supervisor boundary and ordinary missing-channel command refusal. [Results](results.md) records the pending supervised Q checks. No actual preflight, runtime restoration or live approval.
