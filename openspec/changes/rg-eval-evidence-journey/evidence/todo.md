# Local execution checkpoints

Run until all ten tasks have accepted evidence or no remaining task is eligible. Keep one writer on the parity driver. Review 1 checked existing transport assertions and fixture reuse. Review 2 separated deterministic checks, real launchers and browser permissions. Reuse one fixture per run and bound each client.

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- Skipped under the native Codex workflow. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- Local checks only, commits skipped. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- See the per-task evidence in place of the optional reporting workflow. 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [x] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

skip: No external loop, hooks, publishing or commits under the local contract. Use native completion events for checks.

See [the checklist](../tasks.md) and [outcomes](results.md) for the decision and evidence for each iteration.
