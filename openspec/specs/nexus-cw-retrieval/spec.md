# nexus-cw-retrieval Specification

## Purpose

Rank permitted evidence by how well it supports the question and make gaps or conflicts visible.

## Requirements

### Requirement: Find the supporting statement
The local workspace SHALL rank authorized evidence by support and preserve reproducible source locations.

#### Scenario: Find the supporting statement
- **WHEN** both CW-06 reference questions run on each pinned corpus
- **THEN** the proposed selection returns the FR-04 statement at PRD.md line 107 among the first three, with original provenance and no query-specific special case

### Requirement: Show insufficient support
The local workspace SHALL distinguish missing and conflicting support while respecting the input budget.

#### Scenario: Show insufficient support
- **WHEN** queries include exact identifiers, paraphrases, code, disagreement and missing evidence
- **THEN** permitted support is diversified without duplicates, contradictions stay visible and unsupported queries report insufficient evidence

### Requirement: Fail closed on withdrawal
The local workspace SHALL verify the current grant at release and preserve independent keyword operation.

#### Scenario: Fail closed on withdrawal
- **WHEN** an indexed grant changes before result delivery or an optional encoder is absent
- **THEN** withdrawn evidence is denied and an explicit keyword request remains usable with a valid keyword catalog
