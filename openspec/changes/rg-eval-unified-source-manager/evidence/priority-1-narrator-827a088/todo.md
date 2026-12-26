~~~text
### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Read the project checkpoint first using [Resume storage](../references/resume-storage.md). A successful read gives the note and artifacts without requiring a path from the previous session. If the pointer is missing, locate the prior trail through a local transcript under Claude Code's per-project transcripts directory at `~/.claude/projects/<encoded-cwd>/*.jsonl` (where `<encoded-cwd>` is the workspace cwd with `/` → `-`. Do not glob across other directories under `~/.claude/projects/`, that crosses workspace boundaries and reads private chats from unrelated projects), a cloud-agent URL, or a pushed branch. An unavailable or incomplete checkpoint needs diagnosis rather than a silent fallback. For transcript fallback, read the metadata overview and last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep the reduced timeline in the main thread (the **principle-guard-the-context-window** skill).
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. Use the prior trail to recover progress. For claims about human rulings, follow [Claims about human decisions](../../why/references/epistemics.md#claims-about-human-decisions). An agent summary is not the original ruling.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. Recheck claims that affect the remaining work without repeating completed investigations. Read artifacts linked by the resume note, including requested questions or checklists.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (the **principle-prove-it-works** skill). A passing prior self-report is not the proof.

~~~

## Local execution

- skip: transcript fallback, shared skill scripts and external orchestration are outside this repository's instructions. The supplied checkpoint exists.
- skip: later groups, historical deletion, installations and publication remain outside this verification.
- [x] 1. Read the requested focus checkpoint, original protocol and approved OpenSpec context.
- [x] 2. Reconstruct HEAD, working state, 499 raw paths, earlier reviews and pending decisions.
- [x] 3. Identify the open corrected speech check and independent Linux and cleanup requirements.
- [x] 4. Resume verification only. Plan a supervised disposable session and inspect the results in task order.
- [x] 5. Check the inherited focus repair using the real Chromium script, the DOM regression and independent review.
- [x] First plan review. Keep the synthetic page offline after loading. Use operator-controlled Narrator, no personal profiles and no audio collection.
- [x] Second plan review. Require observed speech separate from DOM and process state. Preserve evidence bytes and normalize task marks only in memory for historical comparison.
- [x] Throughput. One operator and one foreground listener at a time. The lead owns task marks and this evidence. Independent review uses read-only checks.
- [x] Prepare a separate minimum approval prompt covering native Linux prerequisites and verification of historical cleanup.
- [x] End the disposable session at the operator's request. Confirm resource disposal and preserve previous task marks.
- skip: corrected listening sequence cancelled before start. No SM07 speech verdict.
