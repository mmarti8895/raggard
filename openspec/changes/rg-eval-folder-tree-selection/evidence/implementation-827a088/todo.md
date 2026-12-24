~~~text
### Feature

**You own the design. Plan, review, verify.** Delegate implementation. Stay in the lead.

1. `how` over the affected subsystem.
2. `architect` for parallel design exploration.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a subagent using your configured feature model (default in poteto-mode's Models section) with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the cross-judge guards the pick. Mandatory: no skip-with-reason escape, and Laziness Protocol does not override it (the gain is review separation, not lines saved). A subagent forbidden to spawn satisfies this by owning the diff directly with the same review separation. No "standing by" reply that waits on a nested agent. **Give every file-writing delegate its own worktree** (spawn it with `isolation: "worktree"`, or hand it an exclusive branch), and do not write files or run a suite in a worktree a delegate still holds. Fencing a file in the brief's prose is not a lock (**principle-separate-before-serializing-shared-state**). Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR**.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner fans out internally after the blocking phase. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.

~~~

## Throughput and scope

- [x] Blocking first steps. Verify all six planning bytes and manifest, baseline and 504 chooser entries. Check status, apply context and declarations of authority.
- [x] Independent workstreams. Isolate collection helpers and unit tests in a disposable copy. Lead owns app UI, related tests, CSS, documents and evidence. Use read-only architecture, security and regression review.
- [x] Shared state. Only the lead integrates the candidate. Preserve the existing source-manager module and chooser ownership. Use one operation token and one canonical selected path set per review.
- [x] Smallest safe decomposition. Keep the folder picker and refresh in one control path. Keep eligibility, digest and budget math in collection.mjs.
- [x] Review 1. Protect the complete hierarchy and all existing limits. Hold eligible metadata only until confirmation, then verify the selected bytes again. No partial fallback.
- [x] Review 2. Keep native disclosure and checkboxes separate. Reconcile the diff before approval without consuming prior state. Invalidate stale approvals and test retry without a baseline.
- [x] 1.1 inspect and measure
- [x] 1.2 select and project
- [x] 1.3 freeze and publish
- [ ] 1.4 refresh, documentation and final verification
- skip: no PR, commits, publication, remote services, narration or other changes authorized. Codex uses an isolated temporary source copy for the delegated unit. Review uses native independent agents.
