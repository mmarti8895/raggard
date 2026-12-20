# nexus-semantic-retrieval Specification

## Purpose

Let operators index approved Git passages locally and offer hybrid search alongside the default keyword search.

## Requirements

### Requirement: Private offline indexing

Nexus SHALL embed approved pinned Git passages locally only on explicit indexed opt-in, with validated pinned assets, private bounded storage and compatible incremental reuse.

#### Scenario: Operator refreshes the catalog

- **WHEN** the operator repeats semantic indexing with --reuse
- **THEN** unchanged compatible records are reused and changed or excluded content cannot survive as stale results

#### Scenario: Model setup is incomplete

- **WHEN** a required file fails verification during semantic onboarding
- **THEN** onboarding fails without publishing a catalog or fetching data

### Requirement: Explicit hybrid evidence

Nexus SHALL expose the same optional repository hybrid mode across MCP, HTTP and Python, preserving lexical defaults, authorization and evidence limits.

#### Scenario: Paraphrase without shared terms

- **WHEN** a hybrid query matches an approved passage by meaning
- **THEN** reciprocal rank fusion can return it with a score explanation, pinned path, commit, digest and verbatim byte range even when keyword search misses

#### Scenario: Degraded retrieval

- **WHEN** only semantic resources are unavailable
- **THEN** keyword results carry a fallback warning and the lexical route

#### Scenario: Invalid scope or authorization

- **WHEN** mode is mixed with explicit IDs or navigation, or a grant is revoked
- **THEN** no evidence is released
