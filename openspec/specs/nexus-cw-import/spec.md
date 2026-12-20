# nexus-cw-import Specification

## Purpose

Let users import documents within passage and storage limits while preserving the original text for citations.

## Requirements

### Requirement: Count only selected passages
The local workspace SHALL apply the passage limit to the proposed enabled set, counting the candidate once.

#### Scenario: Count only selected passages
- **WHEN** a user deselects all guides and a 600-passage archive, then adds a 600-passage README
- **THEN** the preview shows 600 of 1,000 passages and 400 left, saving succeeds and the Pixel7 search opens the exact command in that README

### Requirement: Retain storage limits
The local workspace SHALL enforce total tab storage and individual file limits even when all other sources are disabled.

#### Scenario: Retain storage limits
- **WHEN** a reselect or a 1,001-passage draft exceeds capacity, or disabled documents exhaust storage
- **THEN** the selection remains valid, the draft survives rejection and the dialog names the actual limit and recovery action

### Requirement: Keep source text intact
The local workspace SHALL separate whitespace-free display counts from faithful source storage and evidence locations.

#### Scenario: Keep source text intact
- **WHEN** the input contains leading indentation, blank lines, tabs and Unicode spaces
- **THEN** only the displayed content count ignores whitespace and reopening the saved text preserves meaningful spacing
