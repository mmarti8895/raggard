# Task 3.2 preparation

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: Bounded commands only. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: No commits authorized. Test locally. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [ ] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Completion requires verified live T and teardown on both hosts. Current exit is an explicit live hold after local preparation, documented checks and review. No T credit.

- [x] Blocking first steps. Recover both digests and check runtime ownership before metadata.
- [x] Independent workstreams. Engineering checks Hermes event shapes, security checks isolation, regression checks P.
- [x] Shared mutable state. Lead owns the existing Nexus discovery test pair, results, status, backlog and this directory.
- [x] Smallest safe decomposition. Keep existing discovery usable without inference. Add separate offline authorization and paired event checks. Use one writer for the linked controls.

Plan review 1. FR-08/09 and SCN-07 require approval before transfer, then an exact assistant call and returned result. Compare a reviewed runtime/model/destination tuple to observed settings before invoking a sentinel. Require an ordered start and completion tied to a single call. Keep observations in memory.
Plan review 2. Static metadata cannot verify a tool-capable runtime. Avoid any client launch or transport change. Reuse discovery checks and the independent Git and CLI oracle. Verify offline failures before fixes, then U, coverage, lint, governance, strict validation and independent review. Preserve the old manifests as historical inputs.

The final step remains open. The operator kept live T blocked. The [future prompt](task-3.3-prompt.md) grants no current authority.
