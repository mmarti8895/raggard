# Task 2.3 local run

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: No external hooks or watchers. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: Local verification only, commits prohibited. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [x] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Exit when the real SDK passes S2 on both hosts, fresh reviewers reproduce the controls, all applicable regressions pass and the lead records evidence. Leave unverified rows open.

- [x] Blocking first steps. Confirm the approved seven planning inputs, 31 candidate hashes and SDK process APIs.
- [x] Independent workstreams. Split read-only SDK lifecycle and grant review. Run each OS in its own temporary workspace.
- [x] Shared mutable state. The lead owns the existing integration and unit files in sequence and all task records.
- [x] Smallest safe decomposition. One writer for one session lifecycle. Use native reviewers for independent reproduction.
- [x] Record behavioral failures, corrections and coverage.
- [x] Run both native transports, review and repeat regressions.
- [x] Validate the candidate, record the first unmet criterion and finish only this task.

Plan review one. Use one controlled inbound reply per pending request, with distinct cancel, timeout and peer EOF outcomes. Exercise actual SDK cleanup through the owned process handle. Keep server and example unchanged.
Plan review two. Separate withdrawal and retry identities. Require explicit disposable paths, validate the original again before withdrawal and refuse to restore it. Recheck an independently authorized pair on a different path. The browser has its own parity controls.
