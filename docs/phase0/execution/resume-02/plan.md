# Phase 0 continuation plan

Task ID: RG-P0-DEPS-RESUME-02. Parent task: RG-P0-DEPS. Requirements: CORE-009, CORE-011, CORE-012, HUB-024. Approval prerequisites: RG-P0-PLAN and RG-GATE-ARCH. The existing architecture authorization and current owner request permit isolated qualification, not production implementation.

## Exit condition

Continue through locally executable dependency qualification. Stop when the approved phase satisfies all acceptance criteria, an architectural approval gate is reached, a required owner decision blocks the remaining work, a security invariant cannot be satisfied, or the environment prevents execution. Missing benchmark hardware and model policy never become inferred approvals.

## Pstack workflow

- Read the Principles section of poteto-mode. Completed in this session.
- Phase A: Frame. Recover artifacts, approvals, task graph and environment. Preserve partial-evidence limits.
- Phase B: Design the workflow. Separate artifact qualification from behavioral cache experiments. The lead is the only repository writer.
- Phase C: Run the loop. Each unit has a failing behavioral control where applicable, real upstream execution, bounded effects and a measured result.
- Phase D: Keep the audit trail. Append decisions and evidence pointers to docs/phase0/decisions.tsv at checkpoints.
- Phase E: Verify and hand back. Integrate reviewed artifacts, run relevant regressions, persist unresolved gates and the next work.

Throughput checkpoint: three independent recovery specialists; then two disjoint temporary experiment directories and lead integration. At most four active native agents. No external orchestration or production work.

The local run uses native worker completion messages and bounded terminal sessions. No unattended automation is needed for this bounded continuation. No commit, push, merge, deployment or publication is planned.

## Work units

### RG-P0-DEPS-RECOVERY-02

Dependencies: approved architecture snapshot and prior execution manifest. Scope: verify hashes, planning invariants, task eligibility and host resources. Non-goals: certify runtime or change requirements. Owner: lead with independent test specialist. Acceptance: every current manifest entry matches, the planning validator passes all eight negative cases, and current blockers are explicit. Commands: `python3 -B scripts/verify_planning.py --self-test`; standard-library SHA-256/byte-count comparison and Linux resource observation. Evidence: planning-baseline.json and the independent recovery report.

### RG-P0-DEPS-ARTIFACTS-02

Dependencies: recovery check and existing exact candidate lock. Scope: make artifact verification reproducible and collect artifact-bound Python package/license evidence. Non-goals: production license approval, choosing new package versions, container/model closure or claiming a complete installed SBOM. Specialist ownership: `/tmp/raggard-resume-02/artifacts/`. Lead integration ownership: `evaluation/dependencies/`, `docs/phase0/dependency-results/`, and this continuation directory. Acceptance: selected artifact bytes match locked/registry hashes and package identity; tampered bytes, mismatched identity and absent license evidence cannot be reported as qualified. Commands and exact red/green results accompany the proposed evaluator. Findings remain explicit.

### RG-P0-DEPS-CACHE-02

Dependencies: recovery check, reviewed DSPy wheel and an isolated environment installed from the existing candidate lock. Scope: actual serializer controls and public synchronous/asynchronous LM behavior with response caching disabled. Non-goals: real model/provider calls, credential access, upstream changes, production wrapper implementation, OS containment certification or advisory waiver. Specialist ownership: `/tmp/raggard-resume-02/cache/`. Lead owns the disposable candidate environment and repository integration. Acceptance: exact versions/source identities, useful positive and negative controls, measured cache side effects, and retained raw results. Network/provider/subprocess effects are denied during tests. Setup failures are not behavioral red results.

### RG-P0-DEPS-REVIEW-02

Dependencies: integrated artifacts and observed unit results. Scope: fresh independent gstack test audit, evidence review, relevant regressions and task/traceability updates. Non-goals: unmeasured performance or browser claims. Read-only reviewer has no repository write ownership. Acceptance: findings resolved or explicitly blocking, exact commands/results retained, source PRDs unchanged, planning invariants pass, and no partial result promotes full requirement acceptance.

## Blast radius and boundaries

Changes stay in evaluation tooling, evidence and recovery documentation. Existing production contracts and both PRDs are preserved. Tests import exact upstream candidates only inside a disposable credential-free environment. Artifact inspection does not import downloaded packages. The DiskCache advisory and optional recursion gates remain unresolved unless their complete acceptance criteria are independently proven. A smaller local test cannot satisfy the 32 GiB reference benchmark.

## Pending owner inputs

The evaluation host must meet the approved 8 vCPU / 32 GiB Linux protocol, or the owner must explicitly revise that protocol. Selected model and embedding providers/models, finite spending authorization and egress restrictions are still required. The continuation asks for these decisions while independent local work proceeds.
