## ADDED Requirements

### Requirement: Paired workflow
The RG-EVAL-RUNTIME workstream SHALL compare a deterministic lightweight workflow with pinned LangGraph on identical scoped requests.

#### Scenario: Paired workflow verification
- **WHEN** approved, denied, duplicate, stale, cancelled, expired and over-budget resumes are presented
- **THEN** each engine produces matching decisions and evidence, charges each permitted dispatch once and isolates tenants and nodes.

### Requirement: Durable comparison
The RG-EVAL-RUNTIME workstream SHALL verify durable restart, timeout and recovery behavior on both candidates.

#### Scenario: Durable comparison verification
- **WHEN** a controller loses its lease or a pending operation is interrupted
- **THEN** checkpoint transfer preserves approvals, permissions, evidence, receipts and consumed budgets.

### Requirement: Provider mediation
The RG-EVAL-RUNTIME workstream SHALL require independent accounting across enabled model paths.

#### Scenario: Provider mediation verification
- **WHEN** an optional adapter or isolation proof is unavailable
- **THEN** unsafe paths stay disabled and the comparison remains incomplete.
