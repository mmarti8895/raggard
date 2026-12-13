# Approved PostgreSQL candidate profile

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

- [x] Blocking first steps. Amend and review the concrete alias manifest/contract before alias creation.
- [ ] Independent workstreams. Two read-only runner design perspectives. One implementation writer after design.
- [ ] Shared mutable state. Lead writes manifest/evidence before and after worker; no concurrent repository writers.
- [ ] Smallest safe decomposition. One runner owner covers provenance, profile identity and cleanup together.

## Architect

- [x] Ground
- [x] Sketch
- [x] Agree
- [ ] Implement
- [ ] Scrap (only if evidence invalidates design)

## Arena

- [ ] Frame
- [ ] Fan out
- [ ] Blind judge
- [ ] Pick
- [ ] Graft
- [ ] Verify

Rubric for runner designs: preserve historical pins; verify candidate before imports/execution; minimize duplicated lifecycle/provenance logic; explicit profile identity and fail-closed CLI; testable cleanup and identity controls. No commit or PR publication is authorized.

## Trusted interpreter continuation

The inherited alias revision and partial profile code were reconciled. A single native worker owned runner/tests/README while lead stayed read-only. The worker retained a red22-test run and a green25-test run. Thirteen observation oracles pass. Six historical provenance cases cannot run with missing RESUME-02 inputs. Fresh adversarial review precedes lead-owned live candidate and signal checks. No historical pass or production acceptance is inferred.
