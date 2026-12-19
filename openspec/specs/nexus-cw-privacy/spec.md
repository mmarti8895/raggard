# nexus-cw-privacy Specification

## Purpose

Apply exclusion and redaction rules before processing sources and when displaying results, including after access changes.

## Requirements

### Requirement: Preview safely
The local workspace SHALL exclude ignored inputs before parsing and redact permitted spans before any derived use.

#### Scenario: Preview safely
- **WHEN** a synthetic ignored file, a redacted excerpt and a permitted sibling are selected
- **THEN** ignored content never reaches the parser, the preview and search show only masked values, and the sibling remains searchable

### Requirement: Enforce policy changes
The local workspace SHALL recheck the current policy before displaying or releasing results, including prior turns.

#### Scenario: Enforce policy changes
- **WHEN** a user tightens a rule or withdraws a source with a run pending and an older citation open
- **THEN** stale output stops immediately, old results, history, excerpts and exports cannot disclose it and a new query uses current authority

### Requirement: Respect inherited rules
The local workspace SHALL apply the most restrictive effective rule at every decision and fail closed on inspection errors.

#### Scenario: Respect inherited rules
- **WHEN** a user attempts to relax a mandatory rule or inspection fails
- **THEN** the locked checkbox explains the restriction and the affected content stays unavailable without logging it
