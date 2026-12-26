## ADDED Requirements

### Requirement: FT01 Inspect before offering a selectable hierarchy
Nexus SHALL display only eligible files in a keyboard-operable folder hierarchy after curated-export checks. It MUST keep disclosure separate from selection and protect rejected names and contents.

#### Scenario: Two PRDs in different directories
- **WHEN** a reviewed export contains two PRD.md files under distinct parents and an excluded document
- **THEN** the tree starts unselected, distinguishes both eligible paths and exposes only an aggregate reason for the exclusion
- **AND** selecting a directory includes exactly its eligible descendants and clearing one child leaves its ancestor partially selected

#### Scenario: Unsafe hierarchy
- **WHEN** any submitted path is ambiguous or contains a repository control
- **THEN** the export is refused before content reads and no partial tree is published

### Requirement: FT02 Reconcile the selected subset with remaining capacity
The preview SHALL show selected files, bytes, UTF-16 units and passages, projected tab totals and safe correction guidance. It MUST keep the tree editable on admission excess, disable empty or over-budget approval and enforce hard scan limits independently.

#### Scenario: Default guides change the decision
- **WHEN** a folder selection uses 994 passages and the three enabled starter guides use 19 more
- **THEN** the preview reports 1,013 projected passages and blocks approval until the selection fits
- **AND** selecting only the two example PRDs yields 700 folder passages and 719 total passages

#### Scenario: Exact limits
- **WHEN** every other check passes and the projected totals reach 20 slots, 100,000 UTF-16 units or 1,000 passages
- **THEN** the exact boundary is admitted and one over is refused without dropping a source or revealing an excluded path

### Requirement: FT03 Publish only the frozen selection
Approval SHALL bind the exact selected paths and inspected bytes to one revision. Cancellation, re-selection, changed bytes, expired work and stale approval MUST prevent publication.

#### Scenario: Change after preview
- **WHEN** the last selected file changes to different bytes of the same length before approval
- **THEN** nothing is published and a fresh review is required

#### Scenario: Add or refresh a subset
- **WHEN** the operator explicitly approves only selected children
- **THEN** only those children can be retrieved or cited and a future sibling is never added automatically
- **AND** replacement retains prior suspension and requires a reviewed difference when a verified comparison baseline exists

#### Scenario: Retry after cancellation cleared the baseline
- **WHEN** the previous membership is unavailable after a cancelled refresh
- **THEN** the old source stays unavailable and the operator must explicitly review a full rebuild with no reuse or invented differences
