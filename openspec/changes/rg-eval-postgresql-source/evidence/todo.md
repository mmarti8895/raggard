# Apply offline gate O

- [x] 1. `how` over the affected subsystem.
- [x] 2. `architect` for parallel design exploration.
- [x] 3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
- [ ] 4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
  skip: Lead owns sequential dependencies. Independent native reviewers have read-only scopes.
- [x] 5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
- [ ] 6. Rebase into small, ordered commits. Stack follow-ups.
  skip: The operator excludes commits.
- [ ] 7. If the design is contested, `interrogate` before shipping.
  skip: The design is already approved.
- [ ] 8. Run **Opening a PR**.
  skip: The operator excludes publication.

Step 2 uses the existing independent design reviews and fresh native review of the launcher. The Windows surface has been exercised. The original Unix blocker was resolved with specific approval for two temporary tools. See [results](results.md) for the final scope.

## Throughput checkpoint

- Blocking dependencies follow tasks.md. Only O is approved.
- Independent work includes launcher and transport checks, observer review and browser proofs.
- Lead owns all shared files. Reviewers do not edit. No synthetic authority outside explicit test injection.
- Use one failing observable, minimal fix and verified gate per step. No production driver.

## Plan review

1. CLI accepts an exclusive alias but always declines unapproved live access. Pair through the real server with a test-only capability. Use one per-session state machine with bounded operations and fresh observations. Keep record and file evidence separate.
2. Check active budgets and earlier artifacts first. Register cancellation ahead of work, preserve control access on errors, stage indexes privately, discard obsolete handles. Use existing ranking and fresh browser sessions. Protect the original review and archived evidence.
