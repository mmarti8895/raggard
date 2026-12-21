# Task 3.1 local run

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: No external hooks or watchers. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: Local verification only, commits prohibited. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [ ] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Exit when both P rows have verified client evidence and independent review or the first host prerequisite is identified and all other authorized checks are exhausted.

- [x] Blocking first steps. Verify planning and 2.3 digests, approved scope and native launch options.
- [x] Independent workstreams. Windows containment, WSL runtime inventory and installed client source review are read-only.
- [x] Shared mutable state. The lead owns test gates, isolated test launch, guide, evidence and status records.
- [x] Smallest safe decomposition. One writer owns the opt-in call and local temporary state.
- [x] Demonstrate consent, containment and selection refusal.
- [x] Exercise eligible hosts and document controls or unresolved boundaries.
- [x] Review the integrated diff, rerun gates and record the resume decision.

First plan review. Reject full-trust startup without OS containment. Keep the three permission checks independent from OpenSpec readiness.
Second plan review. Use existing installed entry points only. For Linux evaluate a disposable namespace with no host networking, home or mount access. Never grant the SDK substitute status. Keep code in tests and avoid adding a profile writer to Raggard.

| Iteration | Evidence | P exit |
|---|---|---|
| Recovery | Verified 34 inputs and both host inventories | Pending |
| Gate | Refusal controls red, green, then malformed count controls fixed after review | Pending |
| Isolation | Residual capabilities stopped launch. Corrected masks and denied networking before the CLI | Windows blocked |
| CLI | Reproduced missing native dependency. Verified registration, exact arguments and fresh removal separately | Both hosts blocked |
| Review | [Regressions and validation](verification.md) passed. No runtime list or negotiation | Open |
