## ADDED Requirements

### Requirement: Development baseline
The RG-EVAL-PLATFORM workstream SHALL measure live thin retrieval against reproducible labeled data with the same access rules and workloads for each mode.

#### Scenario: Development baseline verification
- **WHEN** a manifest is replayed
- **THEN** the driver records raw results, recall, citation correctness, denials, latency and resources, with excluded dimensions disclosed.

### Requirement: Fair comparison
The RG-EVAL-PLATFORM workstream SHALL compare RAGFlow, TrustGraph and the thin contender as whole platforms and adapters under the approved rubric.

#### Scenario: Fair comparison verification
- **WHEN** all candidates and inputs qualify
- **THEN** scores include every required dimension and hard gate with identical permissions, workloads, budgets and models.

### Requirement: Adoption decision
The RG-EVAL-PLATFORM workstream SHALL apply all hard gates and the RAGFlow reuse rule.

#### Scenario: Adoption decision verification
- **WHEN** complete measurements pass review
- **THEN** each subsystem has a reviewed decision and replacement evidence.
