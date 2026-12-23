# Task 3.2 W1 offline diagnostic work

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

1. Recheck the approved scope, archived evidence and raw inputs. Reproduce the two rejections with the unchanged W1 helpers. Native role feasibility is bounded by the approved plan and recorded token observation.
2. The lead owns the failing PowerShell tests, integration, evidence and verification. One implementation delegate returns the pure classifier as text without workspace writes. Independent security, architecture and regression reviewers have no write scope.
3. Preserve shared inputs, previous helpers and test gates byte for byte. Write only new test files and this evidence directory. No guest, launch or native inventory adapter.
4. Use one small classifier for a bounded collection of synthetic attributes. Keep classification distinct from the authoritative home count. Validate the integrated behavior on synthetic fixtures.

Review 1. An aggregate can separate directory attributes while withholding names and order. Count alone cannot distinguish reparse entries. Unexpected entries keep blocking regardless of category.

Review 2. Unknown input, incomplete vectors and overflow give no clearance. Use a fixed status and counts, no coercion or free-form fields. Reproduce both rejections independently and together and include a passing control. Do not edit design or baseline gates.

The implementation delegate supplied text only. The lead wrote files and integrated the correction after independent security review. The verification checklist applies only to offline classification and synthetic rejection tests. W1 remains blocked.
