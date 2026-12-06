# RG-P0-DEPS-CACHE-05 plan

Task parent is RG-P0-DEPS. Requirement references are CORE-009, CORE-011, CORE-012 and HUB-024. Dependencies are the retained candidate environment, source manifest, selected design X and approved strict launcher capability probe.

The worker owns only `evaluation/dependencies/cache_containment/`, this evidence directory and `/tmp/raggard-resume-05/cache-lab`. The lead owns integration and independent review.

The result shape is a fixed case ID mapped to the attempted operation, permitted control, observed effect and setup or behavioral outcome.

## Matched feature playbook

1. `how` over the affected subsystem.
2. `architect` for parallel design exploration. Skipping stays as `architect skipped: <reason>`. Do not fold the design decision silently into implementation.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a Codex subagent with a specific scope (file paths, named data shape and its organizing structure per **principle-model-the-domain**, a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions, chosen before the delegate writes logic, and success criteria). Review its diff yourself. When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill instead so the runners surface the alternatives and the blind judge guards the pick. When subagents are unavailable, follow the sequential fallback in `../references/codex-delegation.md`. Own the diff directly, run a separate review pass, and disclose that independent review did not run. When only concurrency capacity is exhausted, schedule additional waves as slots become available. Comments per **Comments**. Surgical edits, re-ground against the source for upstream-derived files. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR**.


The parent completed architect exploration and delegated this unit. Further implementation delegation is skipped because other slots own separate units. Commits, rebases and the PR playbook are skipped for this local evidence handoff. The selected design is uncontested.

## Throughput checkpoint

- Blocking first steps. Verify source hashes and the strict namespace launcher before any pickle read.
- Independent workstreams. Other workers own native inventory and PostgreSQL. This command runs sequentially.
- Shared mutable state. No main-worktree writes. Each execution gets fresh private scratch and output.
- Smallest safe decomposition. One worker owns the child fixture and its domain-specific verifier because their evidence contract is coupled.

## Acceptance and non-goals

Retain actual namespace, scratch, synthetic outside-file and synthetic local-listener controls. Then measure actual Cache and FanoutCache inline and file-backed pickle reads with a fixed print canary. The restricted DSPy serializer must be contrasted with bare DiskCache and the named-cache fallback. Preserve every outcome, including unsafe behavior and setup failures.

No arbitrary code, real secret, provider call, dependency download, production cache, recursive execution or security waiver is authorized. This experiment cannot establish whole-worker syscall policy, aggregate process containment, tenant authorization, complete advisory closure or production acceptance.

Verification commands and exact results are recorded by the command and in the final report. Fresh independent review belongs to the lead.

## Progress

- Read the exact upstream code, retained cache evidence, source manifest, strict launcher result and selected design.
- Retained failing cache, boundary and read-only verifier controls, then implemented explicit classification.
- All 17 final verifier tests pass under normal and optimized Python. The capture checks use actual child processes.
- The normal sandbox denied the parent listener before payload execution. The scoped approved final run completed two boundary records and ten cache records.
- Final fixture and CLI bytes are frozen for the lead's independent review. No production qualification claim is made.

## Review correction

- The independent reviewer reproduced a setup-failure report with CLI exit 1.
- The durable entry-point regression failed before the one-line exit mapping fix. It also covers the distinct behavioral-mismatch exit 1.
- All 18 tests pass under normal and optimized Python after the correction.
- Report metadata and the reproduction guide distinguish raw pipe capture bytes from UTF-8 text after replacement decoding. The capture algorithm is unchanged.
- Historical live evidence remains byte-identical. No new live replay is needed for the early-failure mapping and metadata-only changes. The worker, launcher, source verification and capture behavior are unchanged.
