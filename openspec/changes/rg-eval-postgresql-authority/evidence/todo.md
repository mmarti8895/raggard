# Offline implementation

- [x] 3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
- [ ] 4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
  skip: The approved design serializes the two files in the existing checkout. One lead implements. Independent reviewers have read-only scopes.
- [x] 5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
- [ ] 6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
  skip: Commits and rebase are excluded.
- [ ] 7. If the design is contested, `interrogate` before shipping.
  skip: No contested design or release.
- [ ] 8. Run **Opening a PR**.
  skip: Publication is excluded.

- [x] Blocking checks. Planning and source seals, gate report and disposable reversal before edits.
- [x] Independent work. Architecture and security then engineering and database then regression and UX.
- [x] Shared state. The lead owns both Python files and evidence. No review agent writes files.
- [x] Smallest decomposition. One immutable approval binding, a fenced session, then an independent closed grammar.

Plan review 1 checked the absence of live providers and limited the boundary to verified typed inputs and injected ports. Review 2 separated the commit acknowledgment and the last delivery check to make cancellation observable between them. No linked runtime, external requests or new persistent data.

- [x] Review pass 1 covered rights changes, credential and worker replacement, failure before and after receipt, denial and closure.
- [x] Review pass 2 checked single-owner ordering, redaction, audit separation, strict types, unchanged public interfaces and qualification gaps. See [offline evidence](offline.md).
