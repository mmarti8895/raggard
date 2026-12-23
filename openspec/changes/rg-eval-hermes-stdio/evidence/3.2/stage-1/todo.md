# Task 3.2 stage 1

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: Bounded commands, no persistent watcher. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: No commits authorized. Verify each unit locally. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [ ] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Exit only with verified model-free containment and teardown per guest or recorded evidence of the first unavailable prerequisite. No inference or Task 3.3.

1. Gate edits on both review digests, 51 raw inputs and the exact patch. Confirm the amendment round trip and strict validation.
2. Independent workstreams. Architecture reviews Linux roles, security reviews Windows roles, regression verifies recovery. Lead owns the two amended planning files, disposable commands and stage evidence.
3. Shared state. Preserve the original review and all prior evidence. Serialize guest checks and teardown.
4. Smallest safe units. Check role enforcement and isolation before binding. Only exercise synthetic TCP when the corresponding host qualifies. Run applicable offline regressions and rehash.

First review. An isolated interface alone cannot enforce per-role restrictions. Inspect the allowed tools in each actual guest before deciding.
Second review. Do not mistake connection refusal on an unused port for a policy denial. Avoid suites creating host listeners or grants. Do not start a role process or relax discovery controls to test a missing prerequisite.

Stage 1 remains blocked. See [verification](verification.md) and the partial manifest. Tasks 3.2 and 3.3 are open.
