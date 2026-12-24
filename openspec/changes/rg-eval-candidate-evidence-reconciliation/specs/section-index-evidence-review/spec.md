# Section-index evidence review

## Purpose

Give a local reviewer a reproducible answer about the eight checks for the section-index pilot merge while preserving the results of earlier evaluations.

## ADDED Requirements

### Requirement: Match the tested candidate and scope

The reviewer SHALL record provenance and outcome separately for each check. A current result MUST identify the exact target commit and tree, unchanged tested inputs, check ID, approved scope version, platform, command, observed behavior and verifiable evidence. An operator declaration alone MUST NOT establish a verified pass.

#### Scenario: A historical pass targets another revision
- **WHEN** the same check and scope passed at the earlier closeout
- **THEN** the entry remains stale and unmatched even if its paths appear unchanged
- **AND** the current outcome stays unverified until supported by current evidence

#### Scenario: Platform or scope differs
- **WHEN** a record for the correct revision substitutes agent-only results for paired browser proof or changes a required scope
- **THEN** the reviewer records wrong scope and leaves the required check open

#### Scenario: No usable run
- **WHEN** a check lacks a record, an artifact cannot be verified or the checkout differs from its recorded inputs
- **THEN** the reviewer identifies the missing or invalid proof, withholds credit and names the next action and owner

#### Scenario: An exact run contradicts the contract
- **WHEN** the identified run returns stale content after withdrawal
- **THEN** the reviewer records a behavioral failure and preserves the observation even if another run passed

### Requirement: Reconcile all four groups without expanding authority

The operator SHALL retain separate results for A and B, C and D, E, and both F platforms plus G. A group MUST remain open until every required behavior has current passing evidence and independent review. Manual sign-off and release authorization MUST remain separate decisions.

#### Scenario: Complete local evidence
- **WHEN** all eight checks have complete independently verified passing evidence and no unresolved conflicts
- **THEN** the record may show four locally verified groups while sign-off remains pending and release remains unauthorized

#### Scenario: Denied or interrupted replay
- **WHEN** a needed permission is absent or a run stops before cleanup can be confirmed
- **THEN** the affected proof stays blocked and the reviewer preserves partial observations without granting access
- **AND** resumption requires verified cleanup, valid authority and a fresh check of the candidate and inputs

#### Scenario: Retry after remediation
- **WHEN** a later authorized run repeats the same scope after a failed or incomplete attempt
- **THEN** both attempts remain attributable and the reviewer explains the resolution or leaves the conflict open
- **AND** a new code revision requires its own evaluation
