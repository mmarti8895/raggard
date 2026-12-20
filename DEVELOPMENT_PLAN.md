# Raggard development plan

Status: architecture approved; execute Phase 0 empirical qualification under [the recorded authorization](docs/phase0/execution/architecture-approval.json). Stop at RG-GATE-IMPLEMENT before production application implementation. Current results and blockers are in [tasks/STATUS.md](tasks/STATUS.md).

## Parallel Phase 0 work

Follow [ADR 0014](docs/adr/0014-phase-zero-tracks.md) and the [execution register](docs/phase0/execution/parallel-tracks.md). The ordering below applies to production.

1. For isolated local engineering, follow `engineering_dependencies` in the graph. Start with foundation contracts after architecture approval. Read each subsequent edge against local component evidence. The separately scoped Nexus slice uses the verified journey. Use synthetic inputs for the private database.
2. For early qualification, run independent local measurements under RG-EVAL-PLATFORM and RG-EVAL-RUNTIME while exact dependencies are reviewed. The final comparisons retain RG-P0-DEPS.
3. For production, follow `dependencies` and the original approval and release requirements. No local result changes a production task status. Stop at a missing prerequisite and continue independent work.

## Local workspace evaluation

Use the [local roadmap](docs/requirements/context-workspace/ROADMAP.md) alongside Phase 0. The proposed RG-EVAL-CW tasks use isolated Nexus fixtures. Start with import and citation inspection. Privacy, evidence packing and local ranking can also start after architecture and scope confirmation. These tasks need no production release. A task with its prerequisites met can still require a specific owner decision. Confirm the [boundaries](docs/adr/0013-local-workspace-evaluation.md) before connected work.

Record only component evidence on this path. Full P1 acceptance retains the original RG-CW dependencies. Keep the signed-off architecture, empirical qualification, implementation approval and production release sequence below.

## Ordering

The canonical task records are [backlog](tasks/backlog.yaml) and [dependencies](tasks/dependencies.yaml). Both use JSON syntax, a valid YAML subset, to allow dependency-free verification. Requirement and acceptance records live in [requirements.json](docs/traceability/requirements.json). The generated [RTM](docs/traceability/RTM.md) is the human review view.

1. Complete the planning package, independent review and architecture decision gate.
2. In a separately authorized isolated evaluation lab, select exact candidate artifacts, resolve/build/test their dependencies, complete license/security review and execute the mandatory platform/runtime bake-offs. Finalize adopt/build ADRs. This is evaluation work, not production implementation.
3. Build the accepted foundation with contracts, CI, migrations, identity, tenant-safe policy, canonical evidence and budgets. Prove a thin authorized source-to-evidence slice before expanding.
4. Complete source SDK, six connectors, ingestion, sync/revocation, hybrid retrieval, SQL/code and transport parity. Add resource onboarding UI against those APIs.
5. Build immutable node registry/compiler/bindings, scoped memory guards, authoring UI and output validation. Prove generic-context invariance.
6. Build typed DAGs, checkpoints, human approval and five template packages. Add recursive reasoning only after its separate isolation/budget gate.
7. Execute load/security/quality/restore/usability gates and release preparation. No release, push or deployment without explicit authorization.
8. Implement approved P1/P2 work independently after its dependencies. Never make optional graph/stream/platform services mandatory to pass core P0.

## Task execution

Use pstack for implementation methodology and selected gstack skills for independent verification. The actual installed engineering skill is `plan-eng-review`, not `gstack-plan-eng-review` as a declared skill name. Native Codex specialists perform bounded work with explicit paths and acceptance checks. Use at most four concurrent implementation agents. Separate concurrent repository writers into worktrees; read-only research can share the checkout. The lead integrates and checks artifacts.

A task moves through planned, ready, in_progress, in_review, verified, done or blocked; approval tasks can be awaiting_approval. Only a human acceptance of required approval gates makes their dependent tasks ready. `verified` requires actual command evidence. `done` additionally requires integrated documentation/traceability and resolved review. A task with no executable test yet remains planned even if its test name is specified.

Component tasks contribute to their referenced requirements. They prove only their owned boundaries using contract fixtures and completed prerequisites. They define failing end-to-end cases but do not require future UI or workflow behavior to finish an earlier foundation. `RG-P0-ACCEPTANCE` owns every full P0 acceptance check after all capability, evaluation and security tasks; optional tasks own full acceptance after P0 release readiness. The backlog records `acceptance_stage` and `full_requirement_verification_owner`. The foundation produces executable JSON Schema, OpenAPI and transport types before adapters/UI work; this planning package contains proposed prose contracts only.

## Persistent recovery

At the beginning of a session, read AGENTS.md, ARCHITECTURE.md, accepted ADRs, tasks/STATUS.md, backlog and dependencies. Inspect Git status and changed artifacts. Run the planning validator. Verify the current task's recorded content hashes and prerequisite evidence. Do not rely on the conversation or an agent's self-report.

Choose the earliest ready task in topological order whose scope is approved. Claim ownership in STATUS with task ID, agent, paths and start time before writing. Inspect in-flight owners and use a distinct worktree for a parallel writer. Never erase uncommitted user work. If evidence is missing or stale, return the task to review/blocked rather than assume completion.

At every meaningful checkpoint, append to docs/phase0/decisions.tsv or the task's later decision log. Record the decision, reason, evidence pointer and actual result. Before ending, update task state, exact verification output, artifact/commit hashes, unresolved findings and next task. Persist failed attempts and uncertainty. A crash leaves the task in_progress until the next session audits the artifacts; it does not imply failure or success.

Task dependencies, acceptance and evidence are repository-owned. Codex subagents are ephemeral workers. No Symphony, external orchestration server or production agent framework is introduced.

## Current gates and owner decisions

The final Phase 0 planning handoff asks for architecture approval. The clock clarification, provisional module design, scope reconciliation and evaluation rubric are part of that decision. Product license/distribution, primary workload, tenancy, identity provider, residency/provider policy, retention, event volume and adjudication/approval rules need owner decisions before production.

Exact dependency locks, transitive licenses, complete advisory mapping, sandbox proof, measured platform choice and runtime comparison remain blocked empirical gates. Their absence is recorded rather than inferred from documentation. Approval of the architecture alone does not certify those gates.
