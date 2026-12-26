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

### Requirement: Review searchable and proposed files separately

A paired operator SHALL be able to distinguish the currently searchable subset from proposed changes within existing approved roots. The workspace MUST preserve the existing progress response for existing callers.

#### Scenario: Compare live and pinned roots

- **WHEN** a paired operator previews changed roots with equal-length edits and duplicate basenames
- **THEN** the operator receives a warning before pruning and can identify the root, pin or folder snapshot, active count, added, changed, unchanged, removed and skipped totals and each eligible proposal row's status
- **AND** changed and missing entries lose active access immediately, removed details are withheld and new files require confirmation

#### Scenario: Reject an obsolete review

- **WHEN** progress fails or a late reply arrives after a newer preview with the same digest
- **THEN** only the current matching review can enable confirmation and stale replies cannot change session state or focus

#### Scenario: Empty review with no new authority

- **WHEN** no eligible files are available or a valid search has no matching evidence
- **THEN** the screen distinguishes empty coverage from an empty search, offers the applicable next action and displays no stale citation

#### Scenario: Reject management outside a paired source session

- **WHEN** an unpaired, expired, wrong-origin, wrong-proof, agent or prebuilt search-only client requests the review
- **THEN** the client gains no source information, root selection, control or agent-grant access

### Requirement: Recover a paired review accessibly

The workspace MUST preserve withdrawal, clear stale disclosures and allow keyboard operation through review, progress, interruption and recovery. Only a complete and still-authorized revision SHALL become newly searchable.

#### Scenario: Cancel or withdraw during indexing

- **WHEN** a later batch fails, a user cancels or withdraws a file, or an older worker returns after reset
- **THEN** no partial revision or late result publishes, withdrawn files stay unavailable in that session and the active subset is accurate
- **AND** results, citations and dependent chat state clear on invalidation without altering an agent catalog

#### Scenario: Recover with the keyboard

- **WHEN** a user encounters stale, partial, denied, offline or timeout state at a narrow or wide layout
- **THEN** visible text and an accessible announcement explain the effect and the next safe action, and visible focus reaches that action or the pairing input when a fresh connection is needed
- **AND** retry obtains a fresh review, confirmation applies only to that review, and reconnecting after expiry requires a new authorized session
