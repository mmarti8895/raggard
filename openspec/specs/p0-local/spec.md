# p0-local Specification

## Purpose

Let users search and review approved Git and folder content in a local workspace and verify that stored evidence stays within its authorized scope across interfaces.

## Requirements

### Requirement: Local retrieval modes
The RG-DEV-LOCAL workstream SHALL rank only approved Git and folder passages by keyword, local vector or hybrid search with truthful mode display and original citations.

#### Scenario: Local retrieval modes verification
- **WHEN** an operator opts in and a source is changed or withdrawn
- **THEN** results and chat use the selected mode, recheck current content and exclude withdrawn evidence.

### Requirement: Local experience
The RG-DEV-LOCAL workstream SHALL preserve disclosure, estimates, follow-up, keyboard and recovery behavior.

#### Scenario: Local experience verification
- **WHEN** reviewers use the live local workspace
- **THEN** desktop, tablet and mobile evidence demonstrates usable selection, search and citation review.

### Requirement: Disposable database
The RG-DEV-LOCAL workstream SHALL initialize a private PostgreSQL database with pgvector and reversible versioned storage for approved synthetic evidence.

#### Scenario: Disposable database verification
- **WHEN** an operator reruns setup, refreshes or revokes access
- **THEN** the operation is repeatable, stale and cross-scope rows are unavailable and rollback and restore preserve authorized evidence.

### Requirement: Integrated journey
The RG-DEV-LOCAL workstream SHALL use the verified foundation and retain equivalent authorized evidence across transports.

#### Scenario: Integrated journey verification
- **WHEN** the full local stack runs
- **THEN** all 18 journey steps pass on the integrated system with equivalent authorized identities.
