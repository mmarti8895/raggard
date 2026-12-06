# Apply rg-p0-deps

### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Locate the prior trail. Prefer the native Codex task reader for a task id. If missing context requires a local transcript, resolve only the exact named or current thread id under `${CODEX_HOME:-$HOME/.codex}/sessions/` and verify its opening message. A pushed branch is also a valid trail. Read the metadata overview and last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep the reduced timeline in the main thread (the **principle-guard-the-context-window** skill).
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. The prior trail is authoritative input. Resist the bias to re-derive it.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. A "let me verify from scratch" pass means you're treating the trail as untrustworthy when it's authoritative.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (the **principle-prove-it-works** skill). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.

## Execution checklist

- [x] Complete task 1.1 with direct hash and input checks, then independent review.
- [x] Complete task 2.1 from the verified inventory, then independent review.
- [x] Checked current primary-source disposition for task 2.2 and paused on the unresolved exact-artifact security blocker. Task 2.2 itself remains pending.
- [x] Persist task checkboxes, canonical state, verification and remaining blockers.

## Throughput checkpoint

Baseline recovery is the first dependency. The lead owns repository edits. Native read-only reviewers check bounded evidence. No concurrent repository writers, provider calls, installs, upgrades or product implementation. Existing tests are inherited with exact source bindings, not rerun or relabeled.

Task 5.3 intake also completed with independent review while task 2.1 mapping ran. Final consistency verification and handoff review follow integration.
