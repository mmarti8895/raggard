### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Read the project checkpoint first using [Resume storage](../references/resume-storage.md). A successful read gives the note and artifacts without requiring a path from the previous session. If the pointer is missing, locate the prior trail through a local transcript under Claude Code's per-project transcripts directory at `~/.claude/projects/<encoded-cwd>/*.jsonl` (where `<encoded-cwd>` is the workspace cwd with `/` → `-`. Do not glob across other directories under `~/.claude/projects/`, that crosses workspace boundaries and reads private chats from unrelated projects), a cloud-agent URL, or a pushed branch. An unavailable or incomplete checkpoint needs diagnosis rather than a silent fallback. For transcript fallback, read the metadata overview and last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep the reduced timeline in the main thread (the **principle-guard-the-context-window** skill).
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. Use the prior trail to recover progress. For claims about human rulings, follow [Claims about human decisions](../../why/references/epistemics.md#claims-about-human-decisions). An agent summary is not the original ruling.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. Recheck claims that affect the remaining work without repeating completed investigations. Read artifacts linked by the resume note, including requested questions or checklists.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (the **principle-prove-it-works** skill). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.

## Priority 1 verification

- [x] Checkpoint and exact inputs before fan-out. Use the user-specified repository evidence.
- skip: transcript lookup, skill scripts, commits and PRs are outside this approval.
- [x] First plan review. No application edits. First unverified requirement is SM07 speech.
- [x] Second plan review. Separate the browser-native zoom run from the prior CSS evidence. Use only an isolated test browser and a supervising listener for spoken feedback.
- [x] Independent workstreams. Native reviewer checks the evidence and local tools. Lead alone operates the synthetic browser and writes evidence.
- [x] Shared mutable state. One owner for the foreground window, evidence directory and task marks.
- [x] Smallest decomposition. Keep existing regression evidence if inputs and dependencies are unchanged.
- [x] Verify native zoom, inspect Linux tools and both directories, obtain independent review, run strict checks and seal.
- [x] Run a supervised synthetic foreground sequence with Narrator and verify process disposal.
- [ ] Resolve actual speech observations and any missed announcements.
- [ ] Verify native Linux launcher, protected query and full parity after separate provisioning.
- [ ] Confirm independent disposal of the two earlier directories. Read-only check showed both remain.
