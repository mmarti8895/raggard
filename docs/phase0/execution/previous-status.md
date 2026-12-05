# Raggard Phase 0 status

Status: planning package verified and ready for owner approval. RG-P0-PLAN is done. Stop at RG-GATE-ARCH. Architecture approval is required before production implementation.
Task: RG-P0-PLAN. Scope: user Phase 0 items 1 through 20 and both PRDs. Dependencies: existing PRDs and AGENTS.md. Non-goals: production application code, deployment, publication, tool upgrades and remote Git writes.

## Playbook

- [x] Read the Principles section of the poteto-mode skill.
- [x] Phase A: Frame
- [x] Phase B: Design the workflow
- [x] Phase C: Run the loop
- [x] Inventory every numbered and prose requirement with source locations and acceptance cases.
- [x] Research every named OSS candidate using primary sources. Separate upstream evidence from executed compatibility and security tests.
- [x] Compare independent architecture sketches with a blinded judge.
- [x] Define contracts, threat model, benchmarking strategy and dependency-aware work.
- [x] Run an independent gstack engineering checkpoint and resolve findings.
- [x] Verify traceability and source preservation with a reproducible script.
- [x] Phase D: Keep the audit trail
- [x] Phase E: Verify and hand back

Architect phases: Ground; Sketch; Agree; Implement; Scrap. Ground and Sketch are in scope. Agree is the final user gate. Implement is skipped by explicit user request. Scrap applies only if review disproves the sketch.
Arena phases: Frame; Fan out; Blind judge; Pick; Graft; Verify.
Swarm phases: Frame; Fan out; Aggregate; Report.

## Throughput checkpoint

The lead is the only repository writer. Specialists write isolated research artifacts under /tmp/raggard-phase0 or return read-only reports. At most three specialists run alongside the lead. Research starts with two design alternatives and one dependency investigator. Security and data contracts follow. Review runs after integration.

Definition of done: all requested documents exist; every requirement has a source, acceptance case and ordered task; dependency claims distinguish verified facts from unknowns; independent findings are resolved or explicitly gate approval; no production implementation exists. Runtime bake-off and package security/compatibility gates cannot be passed by document analysis.

Current limitations: no application, lockfile, test suite or Compose deployment exists. The PRD requires an executed platform bake-off before implementation. This run produces the design and executable planning checks. Unexecuted gates remain blockers rather than claimed successes.

## Persistent inventory

- 170 requirement records, including all 37 numbered requirements, 18 scenarios and 18 additional mandatory cases. Priorities remain 155 P0, 14 P1 and one P2.
- 42 ordered tasks. Components prove owned boundaries. RG-P0-ACCEPTANCE owns full P0 behavior after integration. Planned product test commands are not executed results.
- Seven proposed ADRs and six substantive contract documents plus indexes.
- Forty-two threats with controls, negative test oracles and residual risks.
- Upstream evidence for 42 repositories. Exact installed/transitive compatibility, SBOM/license and vulnerability clearance remains pending.

The canonical records are [backlog](backlog.yaml), [dependencies](dependencies.yaml), [requirements](../docs/traceability/requirements.json) and [RTM](../docs/traceability/RTM.md). The [decision trail](../docs/phase0/decisions.tsv) records actual choices and failed checks. Final review and command evidence belong under docs/phase0/.

## Blocked gates

RG-GATE-ARCH needs explicit approval of the proposed architecture, scope reconciliation, contracts, approval-clock clarification and evaluation protocol. Record approver, timestamp, accepted content digest and conditions. No presumed approval or validator result can satisfy this gate.

After architecture approval, RG-P0-DEPS, RG-P0-PLATFORM and RG-P0-RUNTIME require an isolated evaluation lab and retained empirical results. Dependencies are not installed or locked by this run. RAGFlow versus TrustGraph versus the custom contender has no measured winner. DSPy interception, sandbox isolation and narrow-DAG versus LangGraph recovery remain unproven. RG-GATE-IMPLEMENT blocks all production tasks until those results and implementation scope are accepted.

Owner decisions remain on identity provider, distribution/license, workload and event volume, tenancy/residency/provider policy, finite limits, retention and approval/adjudication rules. ADR 0004 retains the literal root deadline unless the alternative approval-wait clock is explicitly approved.

## Recovery and next task

Read AGENTS.md, both PRDs, ARCHITECTURE.md, accepted ADRs and this file. Inspect Git status without discarding user work. Run `python3 scripts/verify_planning.py --self-test`. Check the evidence and artifact hashes before trusting task states. Follow the full recovery procedure in DEVELOPMENT_PLAN.md.

The next task is RG-GATE-ARCH. Stop for the owner's decision. After approval, the next execution task is RG-P0-DEPS, not application implementation. No push, merge, deploy or publish action is authorized.

## Final evidence

The [independent engineering review](../docs/phase0/review.md) resolved five findings with zero open planning defects. The normal validator and eight negative self-tests pass. Exact command output and limitations are in [verification](../docs/phase0/verification.md); [artifact hashes](../docs/phase0/artifact-manifest.json) bind the handoff. No product tests, dependency installations or empirical platform/runtime experiments were executed.
