# Candidate profile execution

### Feature

**You own the design. Plan, review, verify.** Delegate implementation. Stay in the lead.

1. `how` over the affected subsystem.
2. `architect` for parallel design exploration. Skipping stays as `architect skipped: <reason>`. Do not fold the design decision silently into implementation.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a Codex subagent with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). Review its diff yourself. When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the blind judge guards the pick. When subagents are unavailable, follow the sequential fallback in `../references/codex-delegation.md`. Own the diff directly, run a separate review pass, and disclose that independent review did not run. When only concurrency capacity is exhausted, schedule additional waves as slots become available. Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR**.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner fans out internally after the blocking phase. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.

## Throughput checkpoint

- [ ] Blocking first steps. Verify reviewed preparation and restore exact Python artifacts before code or dependency execution.
- [ ] Independent workstreams. One read-only dependency investigator; lead restores inputs. Code ownership starts after prerequisite/design review.
- [ ] Shared mutable state. Lead owns canonical status and manifests. One implementation writer owns postgres_controls. No concurrent writes to shared files.
- [ ] Smallest safe decomposition. One runner owner avoids divergent provenance and runtime profiles. Independent reviewer follows implementation.

## Work

- [x] Restore verified driver/pool inputs.
- [ ] Design explicit profile support against reviewed contract.
- [ ] Red/green candidate provenance/identity behavior.
- [ ] Independent review, regressions and persistent evidence.
- Commit/PR steps skipped. No push, merge or publication is authorized.

## Pause

Library discovery returns null. The concrete alias amendment is proposed, not applied. Design/profile implementation and red/green work remain pending. No code worker was started. Original manifests and historical guards remain unchanged. Independent restoration review and canonical state persist this result.
