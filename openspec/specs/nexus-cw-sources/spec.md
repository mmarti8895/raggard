# nexus-cw-sources Specification

## Purpose

Let users preview, import and refresh Git and folder sources, see coverage limits and verify search results against the original files.

## Requirements

### Requirement: Search the last batch
The local workspace SHALL preview and confirm bounded read-only imports across all eligible files and rank across batches.

#### Scenario: Search the last batch
- **WHEN** the user confirms a 150-eligible-file Git tree and a folder with nested ignores, duplicate basenames, a binary, an outside link and an unreadable item
- **THEN** counts reconcile, every exclusion has a safe reason and a unique term in the last eligible file of each fixture opens at the correct version and line

### Requirement: Refresh safely
The local workspace SHALL publish only verified revisions and enforce revocation independently of refresh.

#### Scenario: Refresh safely
- **WHEN** a user edits one file, deletes another, withdraws a third and cancels a refresh
- **THEN** progress, active revision and retry are visible, no partial snapshot replaces the previous one and withdrawn material disappears from search, caches, history and citations

### Requirement: Bound large sources
The local workspace SHALL cover oversized documents with bounded source-mapped sections or report explicitly incomplete indexing.

#### Scenario: Bound large sources
- **WHEN** a 1,001-line file contains a final-line marker and a later batch fails validation
- **THEN** no partial coverage is claimed and after a successful retry the marker resolves to the original line without lifting query limits
