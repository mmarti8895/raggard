# Reconcile the section-index pilot with the tested revision

## Why

A reviewer needs to know which claims apply to merge `759c11f0`. Nully's pilot lists eight historical passes against closeout `f28be323`. It leaves four requirement groups open. The [comparison](matrix.md) found changes in query handling, publication and parity since closeout. A prior pass cannot decide whether the merged behavior works.

## What Changes

- Define when a reviewer may accept a local section-index check for this exact merge. Keep evidence provenance, observed behavior and approval separate.
- Plan a fresh isolated replay. Check denial and cancelled refresh first. Preserve native Windows, paired Chromium and Linux agent boundaries.
- Produce one candidate record with eight dispositions, including any missing proof. Preserve the pilot and previous OpenSpec evidence verbatim.

## Capabilities

### New Capabilities

- `section-index-evidence-review`: A local review procedure that admits or rejects evidence for the eight pilot checks and records an independently reviewed disposition for each group.

### Modified Capabilities

None. Existing [indexing behavior](../../specs/nexus-incremental-indexing/spec.md) supplies the acceptance criteria. The archived change stays closed.

## Impact

Only reviewers and local evaluation operators gain a new decision procedure. No application, CLI, schema, OpenAPI, dependency, CI or production change. No PatchProof installation, mandatory gate or automatic sign-off. No new grants, live data, provider access, PostgreSQL work or change to Phase 0 holds.

Read the [design](design.md), [review rules](specs/section-index-evidence-review/spec.md), [replay plan](verification.md), [tasks](tasks.md), [planning record](todo.md) and [review](review.md). This proposal authorizes no replay.
