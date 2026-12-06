## Why

Raggard's existing RG-P0-DEPS task has useful measured evidence but incomplete dependency acceptance. This change gives the remaining qualification work an OpenSpec task list while preserving the repository's approved requirements and recorded blockers.

## What Changes

- Represent the existing qualification requirements in an OpenSpec delta specification.
- Reconcile prior artifact hashes, test receipts and independent reviews before new experiments.
- Complete exact-artifact security, license, compatibility, containment and maintenance evidence where prerequisites permit.
- Persist verification and unresolved conditions in the canonical backlog, status and traceability records.
- Keep paid evaluation spending at $0 and retain all approval gates. Preparing these artifacts does not approve a dependency or production implementation.

## Capabilities

### New Capabilities

- `dependency-qualification`: An OpenSpec representation of existing CORE-009, CORE-011, CORE-012 and HUB-024 qualification obligations. This adds no new product requirement.

### Modified Capabilities

None. No existing OpenSpec specifications exist. Approved PRDs, contracts and acceptance criteria remain authoritative.

## Impact

Potential execution work is limited to evaluation/dependencies, eval/manifests, docs/phase0 dependency evidence, and repository task/traceability records. Application APIs and runtime behavior do not change in this preparation.

Pstack remains the implementation methodology. Gstack supplies independent verification at relevant checkpoints. OpenSpec records this change's artifacts and checklist. Native Codex specialists use separate ownership, with at most four concurrent implementation agents and lead integration.

RG-GATE-ARCH is recorded as complete. RG-P0-DEPS remains blocked. RG-P0-PLATFORM, RG-P0-RUNTIME and RG-GATE-IMPLEMENT cannot be passed by this proposal. No upgrades, security waivers, pushes, merges, deployments or publication are authorized.
