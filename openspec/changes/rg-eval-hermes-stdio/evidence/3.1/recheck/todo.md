# 3.1 recovery and discovery

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: Local checks only, no watchers or external hooks. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: No commits authorized. Verify each observation locally. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [ ] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Exit when both P rows pass or every remaining path needs an external prerequisite. Leave unchecked rows open.

The lead owns disposable state and evidence. Independent read-only reviewers check Windows containment, Linux provenance and SDK drift. No shared writers.

Review 1. Preserve the original manifest. Compare the new Git head and rerun only affected SDK behavior with fresh grants.
Review 2. Require a verified wheel before use, deny ordinary profile access and external traffic, and separate config readback from live discovery.

- [x] Recheck approved inputs, prior coverage and the changed standalone example.
- [x] Check Windows containment and WSL package provenance.
- [x] Run eligible isolated discovery and verify cleanup.
- [x] Record checks, independent findings and remaining decisions.

| Check | Result |
|---|---|
| Historical hashes | Example changed, live checks repeated on both hosts |
| Windows preflight | Consented offline feature activation requires restart |
| Linux prerequisite | Verified and staged pinned wheel, import passed |
| First live probe | Watchdog stopped stalled CLI, reproduced missing asyncio wakeup |
| Corrected isolation | Verified wakeup, denied network, real CLI and fresh registry passed |
| Empty include | Server advertised one tool, registry exposed none |
| Teardown | Removed disposable state and wheel. Windows P stays open |
