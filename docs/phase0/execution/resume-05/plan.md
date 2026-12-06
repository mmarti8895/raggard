# Phase 0 recovery and qualification run

Task RG-P0-DEPS-RESUME-05 belongs to RG-P0-DEPS. The lead owns repository integration. Started 2026-12-05T04:15:55.211872+00:00.

## Matched playbook checklist

The following source steps are retained verbatim. Completion is tracked below.

### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Locate the prior trail. Prefer the native Codex task reader for a task id. If missing context requires a local transcript, resolve only the exact named or current thread id under `${CODEX_HOME:-$HOME/.codex}/sessions/` and verify its opening message. A pushed branch is also a valid trail. Read the metadata overview and last messages first, then scan back for the decision points. Parse a long transcript in a subagent and keep the reduced timeline in the main thread (the **principle-guard-the-context-window** skill).
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. The prior trail is authoritative input. Resist the bias to re-derive it.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. A "let me verify from scratch" pass means you're treating the trail as untrustworthy when it's authoritative.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, or postmortem a failed run. The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (the **principle-prove-it-works** skill). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.

### Autonomous run

**You own the exit condition. Define done, then drive to it without stopping.**

1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
2. Pick a Codex-native wake mechanism. In the app, use a heartbeat automation. For a bounded local run, use a watcher task or terminal session that rechecks the predicate. An event to watch (CI, a merge, a ref advancing) gets an event watcher with a time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
   Sequence the work via the **sequence-verifiable-units** principle skill, verifying each unit before the next instead of batching checks at the end.
4. Mid-run discoveries are yours. Address broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups, and fixable drift yourself via poteto-mode. Put out-of-band fixes in their own PR. Do not park reversible work for the human. Surface only irreversible actions, genuine product or preference calls no experiment can settle, or a real dead end. Keep the predicate as the main drive, and return to it after each side fix.
5. Checkpoint every iteration via the **show-me-your-work** skill, a row for what changed and whether the predicate moved.
6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

**Reply:** the exit condition, iterations run, what landed, what was discarded, final predicate state.


## Execution checklist

- [x] Locate and verify the repository trail and prerequisite evidence.
- [x] Reconcile OAuth attempt 24955 from its actual exit receipt.
- [x] Read the approved requirements, architecture, contracts, task graph and acceptance records.
- [x] Frame the specialist coverage matrix.
- [x] Fan out independent dependency, containment and PostgreSQL investigations.
- [x] Aggregate observations and choose the smallest unblocked qualification units.
- [x] Execute the selected implementation units with behavioral controls and independent review.
- [x] Finish independent native advisory evidence and final trail review.
- [x] Report verified evidence and persist task state and traceability.

## Throughput checkpoint

- Blocking first steps. Verify approved scope, existing changes and prerequisite artifacts before experiments. Paid spending remains zero.
- Independent workstreams. Dependency notices, containment and PostgreSQL qualification can be investigated separately. OAuth reconciliation belongs to the lead.
- Shared mutable state. Only the lead writes the shared repository. Read-only investigators cannot edit it. Any implementation worker receives an isolated checkout or temporary artifact directory before writing.
- Smallest safe decomposition. Three specialist investigations run beside lead recovery. Each returns one bounded report. Additional work is selected from actual findings.

## Exit predicate

Continue all unblocked approved Phase 0 work. Stop at RG-GATE-IMPLEMENT when dependency and platform/runtime acceptance evidence is complete, or record an actual human, architecture, security or environment blocker that prevents further progress. A completed subtask is not the exit predicate.

## Scope and controls

No production implementation, paid provider calls, dependency upgrades, pushes, merges, deployments or publication. Preserve existing edits. Planning and architecture decisions remain authoritative. Verify inherited evidence against artifacts without redoing completed experiments.

The autonomous playbook's commit and PR steps are skipped for this local evidence run. The repository forbids automatic push or merge. No external orchestration is introduced. The active native session coordinates bounded commands and checks completion at each checkpoint.

## Host discovery evidence

PASS. The current user invocation delivered a skill block named pstack:poteto-mode with its path and full instructions. This confirms this invocation loaded. It does not prove all other Pstack skills are exposed, nor does it infer plugin configuration from readable files.

## Qualification design checklist

Architect phases are Ground, Sketch, Agree, Implement, Scrap. Arena phases are Frame, Fan out, Blind judge, Pick, Graft, Verify. These phases precede new helper code. Two fresh design lanes compare independent domain-specific CLIs with a declarative case runner. The gradeable rubric is behavior observability, artifact provenance, boundary isolation, ease of independent replay and implementation size, each scored 0 to 5. The lead integrates only after a fresh blind review. No human design checkpoint was requested.

## Additional continuation checkpoint

The completed native, PostgreSQL, cache and OAuth units do not end Phase 0. A read-only assessment identified serialized-key qualification as independent remaining work. The host safety filter blocked its delegated design request, so no such experiment ran. A separate native advisory mapping now proceeds by downloading public data and comparing locally. Billing confirmation and reference hardware remain external prerequisites.

## Stop record

The bounded implementation/evidence units and independent reviews are complete for this continuation. Phase 0 remains incomplete. Exact PostgreSQL fix applicability and broader dependency/security acceptance are unresolved; billing is explicitly unverified, reference hardware is insufficient, and the serialized-key follow-up hit a recorded host filter. No production acceptance is promoted. Current recovery state, unfinished engineering, exact review commands, scan triage and source/evidence hashes are retained in REPORT.md, handoff-state.json and the final snapshot.
