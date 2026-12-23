# Prompt C work log

- [x] Read the Poteto Mode principles and use the installed Codex mapping.
- [x] 1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
- [x] 2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
- [x] 3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
- [x] 4. Apply the **unslop** skill to the reply.
- [x] Blocking first steps. Verify report, planning and candidate hashes and establish baseline validation.
- [x] Independent workstreams. Partition architecture, database, security, engineering, UX and regression review. Lead owns all proposal files.
- [x] Shared mutable state. Preserve the source change. Serialize edits and seal only after review.
- [x] Smallest safe decomposition. One new private capability. Separate pure policy work from fixture authorization and live acceptance.
- [x] Check every scenario against the task matrix, links, upstream facts, strict change and strict tree. Rehash previous inputs.
- [x] Return decision and Prompt D for the eligible subset.
- [ ] Implementation, live tests and publication.
  skip: Prompt C permits a proposal only. Repository rules exclude plugin scripts, external orchestration and automatic PRs.

Plan review 1 found a dependency cycle if the source worker had to prove its own prerequisites. Use an independent fixture qualification before source integration. Review 2 identified that a single source connection cannot carry audit writes. Require separate control storage, roles, budgets and approval before live tests.

Prompt C checked the original source seal and report. The strict baseline was 31/31. The new change passed and the strict tree reached 32/32. The [review trail](decisions.tsv) records six independent native review scopes. No application code changed. The implementation checklist is [tasks.md](tasks.md).
