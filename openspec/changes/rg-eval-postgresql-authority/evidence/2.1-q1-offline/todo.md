# Task 2.1 offline supervisor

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
- [ ] 7. If the design is contested, `interrogate` before shipping.
- [ ] 8. Run **Opening a PR**.
- skip: 6 and 8. No Git history or publication approval.
- skip: 7. The user approved the exact design. No shipping.

## Throughput and plan

- Gates first. Verify 347 inputs and all prior seals. Rehearse the approved amendment and reversal. Apply once and validate.
- Independent work. Delegate the resource meter and test fragments by message. Native reviewers inspect security, architecture and regressions without edits.
- Shared state. The lead owns both files, evidence and integration. One external generation and one compare-and-swap slot serialize all custody changes.
- Smallest safe decomposition. Use frozen permits, snapshots and receipts. Keep host calls behind injected ports. Reuse Authority and lab.preflight. No live issuer or default adapter.

Review one matched PA01, PA04 and PA07 with the permitted two paths. Review two separated custody before staging from the one inner reserve and kept pending acknowledgment durable after exit. Do not mark 2.1 complete on mock results.

## Outcome

Verified the resource meter, injected control paths, static byte comparison, crash fencing, final acknowledgment and refusal boundaries offline. The lead integrated the meter fragment. The reviewers had no write paths. The approved two Python files are the only implementation changes. Operational proof is outstanding. See [results](results.md) and [decision](decision.md).
