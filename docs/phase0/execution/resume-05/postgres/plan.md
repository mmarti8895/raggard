# RG-P0-DEPS-PG-05

Requirement references are CORE-009, CORE-011, CORE-012 and HUB-024. Dependencies are RG-GATE-ARCH, the unchanged candidate lock and the retained exact PostgreSQL/libpq assets. The selected design is ../design/synthesis.md.

The scope is prepared statement growth, async pool cancellation and close, and synthetic tenant marker reset. No product implementation, namespace matrix rerun, pgvector, model call, upgrade, RLS proof or dependency acceptance is included.

Acceptance requires bounded actual observations, literal failing controls, genuine red/green oracle tests, identity hashes, preserved partial evidence and observed shutdown of the owned server. Setup failures cannot satisfy a behavioral control. The lead integrates and independently reviews the result.

The feature playbook checkpoints are recorded below.

1. `how` over the affected subsystem. Complete through the retained source and qualification-grounding.md.
2. `architect` for parallel design exploration. Complete through designs X and Y and the lead's synthesis. No duplicate design round.
3. Write the throughput checkpoint as four todo items.
   - Blocking first steps. Verify observation classifiers before starting a fresh cluster.
   - Independent workstreams. This worker owns only postgres_controls and postgres evidence. Native and cache workers use separate worktrees.
   - Shared mutable state. Each live run uses a new private cluster. Retained assets are read-only.
   - Smallest safe decomposition. One writer owns the coupled cluster and async pool lifecycle.
4. Delegate code-writing to a Codex subagent with a specific scope. This worker is that scoped delegate. The lead owns independent review.
5. Verify on the matching surface. Initial and intermediate results are retained. Provenance and SIGTERM repairs pass 17 targeted tests, the live interruption regression, and all 13 observations in run-05. Independent review reproduced those results, then found a skipped FIFO. Two new failing-before cases now pass with the other tests, for 19 total. The actual retained FIFO probe is rejected. No live case code changed during this final preflight repair. Fresh review of that repair remains pending.
6. Rebase into small, ordered commits. Skip. The lead integrates owned files without local commits.
7. If the design is contested, `interrogate` before shipping. Skip. The lead accepted the synthesis.
8. Run **Opening a PR**. Skip. This assignment returns local artifacts for review.

Use the unchanged candidate interpreter and sanitized environment specified in evaluation/dependencies/postgres_controls/README.md for the oracle and provenance tests. The CLI owns a fresh directory under /tmp/raggard-resume-05/pg-lab and captures commands, outcomes, hashes and shutdown there. The report distinguishes observed dependency defects from passing mitigations.
