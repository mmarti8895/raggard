# nexus Specification

## Purpose

Let users run local workflows, inspect the evidence behind results and keep their workspace preferences across visits.

## Requirements

### Requirement: Inspect local evidence
The workspace SHALL execute typed local workflows over user text and distinguish results from unavailable provider telemetry.

#### Scenario: Ask and inspect
- **WHEN** a user runs a valid pipeline on a matching text
- **THEN** the workspace shows attributable excerpts, selection reasons and observed execution steps

#### Scenario: Invalid or empty input
- **WHEN** input is missing or a connection is incompatible
- **THEN** the user receives actionable feedback without fabricated results

### Requirement: Accessible engineering workspace
The client SHALL provide a responsive keyboard-operable workspace with persistent layout preferences.

#### Scenario: Revisit
- **WHEN** a user changes theme and reloads
- **THEN** layout preferences survive when storage is available and private text is absent
