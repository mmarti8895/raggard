## Purpose

These requirements represent existing RG-P0-DEPS obligations for CORE-009, CORE-011, CORE-012 and HUB-024 in OpenSpec. They do not replace either PRD or grant an existing approval gate.

## ADDED Requirements

### Requirement: Exact artifact qualification

The qualification dossier SHALL identify exact immutable artifacts, supported interpreter versions, dependency relationships, hashes, licenses and required notices. It MUST distinguish collected inventory from independently accepted coverage, including native, transitive, vendored, runtime, model and image assets.

#### Scenario: Inventory has incomplete coverage
- **WHEN** a wheel inventory passes but native notices or runtime licenses remain unresolved
- **THEN** the dossier records the successful inventory and the missing coverage separately
- **AND** RG-P0-DEPS remains incomplete

### Requirement: Security disposition requires evidence

The dossier SHALL record dated advisory evidence and applicability to the exact selected artifacts. Adoption MUST satisfy the existing criterion of no unaccepted critical or high exploitable vulnerability. False positives or exceptions MUST have named documented approval where required by the canonical acceptance criteria.

#### Scenario: Distribution patch applicability is unknown
- **WHEN** authoritative records do not establish whether the retained PostgreSQL artifact contains the relevant fix
- **THEN** the disposition remains unresolved
- **AND** version age, missing patch-name strings and an empty advisory response do not count as acceptance

### Requirement: Compatibility and containment are observed

Evaluation SHALL verify required compatibility, isolation and replacement contracts using exact selected artifacts. Optional recursion and product caching MUST remain disabled while their security gates are unproven. A blocked or unexecuted test MUST NOT be credited as a pass.

#### Scenario: The host prevents a required experiment
- **WHEN** a safety filter blocks a delegated experiment
- **THEN** the dossier records the blocker and leaves the affected qualification pending
- **AND** the experiment is not retried through another tool to bypass the restriction

### Requirement: Maintenance and replacement evidence is retained

Dependency decisions SHALL include maintenance, unresolved-issue response, abandonment risk, migration cost and replacement evidence. Commit counts or popularity alone MUST NOT establish acceptance.

#### Scenario: A maintained candidate lacks replacement evidence
- **WHEN** current maintenance is documented but required replacement contracts remain unverified
- **THEN** the completed maintenance evidence is retained
- **AND** the missing replacement checks remain pending

### Requirement: Evaluation preserves spending and benchmark limits

Evaluation MUST preserve the owner's $0 paid-spending limit and approved data policies. OAuth success MUST NOT be treated as billing verification. Local development measurements MUST remain distinct from reference benchmark acceptance.

#### Scenario: Authorization succeeds without billing confirmation
- **WHEN** identity and model catalog checks succeed but allowance-only billing is unverified
- **THEN** inference remains disabled
- **AND** no new sign-in starts before the required billing confirmation is recorded
- **AND** authorization evidence is retained without claiming model-generation or cost acceptance

#### Scenario: The host does not meet the reference profile
- **WHEN** measurements use a host below the approved reference memory requirement
- **THEN** results are labeled local development measurements
- **AND** the reference profile remains unchanged unless explicitly approved

### Requirement: Completion preserves traceability and gates

Each completed task SHALL retain prerequisites, scope, actual verification commands and results, source hashes, independent review and requirement references. Canonical task state and OpenSpec checkboxes MUST agree on verified completion. Missing evidence or unresolved acceptance MUST keep the task incomplete.

#### Scenario: OpenSpec artifacts are complete but qualification is not
- **WHEN** proposal, design, specifications and tasks exist while security or dependency acceptance remains unresolved
- **THEN** only artifact preparation is complete
- **AND** RG-P0-DEPS, downstream task prerequisites and RG-GATE-IMPLEMENT are not promoted
