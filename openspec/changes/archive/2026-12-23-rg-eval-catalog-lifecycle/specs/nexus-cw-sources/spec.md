## ADDED Requirements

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
