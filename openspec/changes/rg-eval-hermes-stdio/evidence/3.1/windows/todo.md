# Task 3.1 native Windows verification

- [x] 1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
- skip: Bounded local checks, no watchers. 2. Pick the wake mechanism using Claude Code's `loop` skill (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
- skip: Commits prohibited. Verify changes locally. 3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
- [x] 4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
- [x] 5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
- [x] 6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

Exit when Windows P has real client and cleanup evidence alongside retained WSL P, or after recording a verified external prerequisite.

The lead owns the guest, fixture, evidence and status edits. Independent read-only reviews cover Linux inputs, the Windows launch boundary and local runtime inventory.

Review 1. Check the 42-file manifest and seven planning inputs before staging. Preserve WSL results and prior edits.
Review 2. Verify the guest boundary before launch. Only an isolated report directory may accept guest output. Run the real installed client from a fresh home.

- [x] Check authority, no-consent refusal and retained evidence.
- [x] Verify Sandbox settings and run Windows P if eligible.
- [x] Review the results, verify cleanup and record the checkpoint.

| Iteration | Outcome |
|---|---|
| Recovery | All 42 prior hashes and the seven planning inputs matched |
| Offline preflight | Separate approval for the first-use Sandbox client. Read-only mapping and inactive external adapters verified |
| First Windows trial | Numeric args diagnostic insufficient. Stopped and disposed |
| Diagnostic replay | Distinguished refused IPv6 probe from MCP events. Preserved the refusal |
| Final trial | CLI and both fresh registry checks passed. Negative filter exposed zero tools. Rechecked removal twice |
| Independent review | Guest observations confirmed. No remaining sandbox or temporary staging root |
