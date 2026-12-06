# RG-P0-OAUTH-DIAGNOSTICS-05

Requirement references are FR-10, CORE-015, CORE-016, CORE-017 and the approved OAuth evaluation isolation and evidence constraints. The task depends on the reviewed evaluator and `../oauth-diagnosis.md`.

The scope is fixed-category callback diagnostics. Non-goals are parser relaxation, identity or billing changes, memory guard changes, real login, provider requests, and credential inspection. The data shape is a private typed callback rejection and a fixed per-listener count map. Receipt availability is explicit. A terminated worker cannot supply counts.

## Feature checklist

1. `how` over the affected subsystem. Done. `_Attempt.parse` validates and consumes a matched result. `_Attempt.wait` owns socket reads and generic responses. `run_smoke` owns admission and outcome receipts. `_supervise` cannot recover a killed worker's counters.
2. `architect` for parallel design exploration. Architect skipped here because the parent already compared and selected the typed rejection in `../oauth-diagnosis.md`. The rejected instance-local rejection method would mix parser validation with accounting and count direct probes.
3. Write the throughput checkpoint as four todo items.
   - Blocking first steps. Read the approved diagnosis and existing guards, then capture behavioral red tests.
   - Independent workstreams. Not applicable. Source, tests, and evidence describe one coupled change.
   - Shared mutable state. Each listener owns its count map. The supervisor receives no callback data.
   - Smallest safe decomposition. This delegated worker owns the surgical patch. The lead schedules fresh independent review.
4. Delegate code-writing to a Codex subagent with a specific scope. Done by the lead. This worker owns the specified evaluator, tests, README, and this evidence directory in the isolated worktree.
5. Verify on the matching surface. Done. All 48 evaluator tests passed. The real CLI parser, supervisor, and listener also completed a synthetic authorization-only flow. The isolated test replaces outbound transport and process preflight. Its redacted receipt is `synthetic-cli-receipt.json`.
6. Rebase into small, ordered commits. Stack follow-ups. Skipped because this task returns a reviewed patch to the lead and does not authorize commits or integration.
7. If the design is contested, `interrogate` before shipping. Not applicable. The parent selected the design and prohibited guard changes.
8. Run Opening a PR. Skipped because this task authorizes local implementation and independent review only.

Acceptance requires fixed-category classification, listener-only bounded counts, no secret-bearing diagnostics, unchanged valid callbacks and browser text, and unavailable diagnostics on hard kill. Every original test must continue to pass.

Verification command is `/tmp/raggard-resume-02/candidate-venv/bin/python -I -m unittest discover -s evaluation/oauth/tests -v`. Red, green, synthetic CLI, and source-hash evidence will be retained in this directory.
