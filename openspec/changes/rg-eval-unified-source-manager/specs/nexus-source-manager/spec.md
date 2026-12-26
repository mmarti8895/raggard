# Nexus source manager

## Purpose

Let people choose one source type, review exactly what will be added and manage participating sources without broadening access.

## ADDED Requirements

### Requirement: SM01 Choose one source type
The workspace SHALL present Files, Folder, Git Repository, Database, Website and Paste Text together with accessible single-selection controls, icons, descriptions, availability and safe explanations. It MUST open unselected, warn about draft loss and expose only the selected type's applicable inputs.

#### Scenario: Open from any existing entry point
- **WHEN** the operator opens Add Source from Sources, the composer or the command palette
- **THEN** all six choices are visible in one group, no configuration is active and the disabled primary action explains the next step

#### Scenario: Switch during review
- **WHEN** a user switches from a pending Files review to Paste Text and the read later succeeds or fails
- **THEN** only Paste Text is selected and expanded, old content and proofs are discarded and no late message, focus change or publication occurs
- **AND** selecting a type alone causes no reads, connection, indexing or retrieval

#### Scenario: Attempt an unavailable action
- **WHEN** an unavailable choice is activated even through a forged event
- **THEN** no fields accepting protected data, requests, permission changes or successful states result

### Requirement: SM02 Review independent files together
The standalone workspace SHALL accept one or more eligible UTF-8 Markdown or text files in one picker. It MUST bound metadata before content reads, inspect original names and content, allow individual removal and label correction and preserve independent document and citation identity.

#### Scenario: Two notes
- **WHEN** the operator selects a .md and a .txt file together
- **THEN** the preview shows safe names, formats, individual and aggregate sizes, eligibility and projected document, storage and passage use
- **AND** one confirmation publishes both as separately included and independently searchable documents

#### Scenario: Collisions and exclusions
- **WHEN** names conflict, an item is excluded or the final read fails
- **THEN** nothing is published, blocked names are concealed, disallowed names are rejected before reading their contents and each row can be identified safely for removal
- **AND** renaming an eligible document or removing a problem row recomputes the exact remaining review without silent truncation or loss of privacy flags

#### Scenario: Preserve the reviewed version
- **WHEN** one file contains a BOM, CRLF and indentation or the user deliberately edits its preview
- **THEN** unchanged inspected text retains its exact spacing and edited text is rechecked and explicitly identified as the source of evidence

### Requirement: SM03 Review pasted text
The standalone workspace SHALL provide labeled source name and multiline text fields, a policy-safe preview, meaningful character counts and projected capacity.

#### Scenario: Correct a draft
- **WHEN** text is blank, a name is missing or the proposed set exceeds a limit
- **THEN** the reason and correction are visible, safe edits survive rejection and confirmation remains disabled

#### Scenario: Confirm a note
- **WHEN** the operator corrects the draft and explicitly adds it
- **THEN** one enabled source contains the reviewed text with meaningful whitespace intact and excluded content cannot enter derived results

### Requirement: SM04 Add a named folder
The standalone dialog SHALL reuse the curated folder review, hierarchy, eligibility, limits and snapshot approval. It MUST describe one-time tab storage and MUST NOT infer future access.

#### Scenario: Nested names
- **WHEN** two reviewed children share a basename under different directories
- **THEN** the expandable tree distinguishes their relative paths, shows eligible and excluded counts, sizes and capacity, and one confirmation creates one included source
- **AND** each citation identifies the correct child, revision and exact byte span

#### Scenario: No eligible children
- **WHEN** a picker is unavailable or denied, a selection is unsafe, or all children are excluded
- **THEN** an accessible explanation and safe alternative are shown, no content is published and protected paths are absent

### Requirement: SM05 Confirm only the current complete review
The workspace SHALL make **+ Add to context** the single explicit confirmation for an Add operation. It MUST require exactly one supported type, valid required fields, current authorization, a complete nonempty eligible review, sufficient capacity and no conflicting operation. It MUST recheck before committing all candidates together exactly once.

#### Scenario: Combined capacity
- **WHEN** individually valid items together exceed stored slots, text or enabled passage limits
- **THEN** confirmation explains the limiting budget, counts disabled storage and reservations correctly and leaves all existing data intact
- **AND** the exact boundary succeeds when all checks pass

#### Scenario: Duplicate or implicit submission
- **WHEN** Enter is pressed in a field or the primary action is repeatedly activated
- **THEN** editing does not submit and explicit activation creates at most one publication for the reviewed operation

#### Scenario: Review changed
- **WHEN** the selection, content, permission, policy or available capacity changes after validation
- **THEN** stale confirmation cannot publish any item and the user must review current inputs again

### Requirement: SM06 Dismiss and recover safely
The workspace SHALL offer X, Cancel and Escape, show progress for staged work and support safe stop before commitment. It MUST reject obsolete work, keep unrelated sources usable and require explicit retry.

#### Scenario: Dismiss before submission
- **WHEN** the user closes Add Source by X, Cancel or Escape even while reading
- **THEN** the draft and its authority are discarded, sources, search scope and existing evidence remain unchanged and reopening begins empty

#### Scenario: Stop while indexing
- **WHEN** a user cancels after confirmation but before the complete result commits
- **THEN** progress identifies the source and known processed and remaining work, no partial source is visible and late results cannot install data or move focus

#### Scenario: Recover from failure
- **WHEN** processing fails, times out or cleanup is uncertain
- **THEN** the status gives a safe next action, uncertain work prevents conflicting retry and a new review after safe cleanup can publish once without restoring withdrawn access

#### Scenario: Finish while scoped
- **WHEN** a new batch commits while the operator searches only an earlier folder
- **THEN** the new sources immediately appear included in Sources and the existing narrow scope stays visible with a way to choose all selected sources

### Requirement: SM07 Operate accessibly on narrow and wide screens
The dialog SHALL provide keyboard operation, focus containment and restoration, accessible validation and progress, readable contrast, visible non-color state cues and reachable actions in both themes.

#### Scenario: Keyboard only
- **WHEN** a keyboard user opens, selects, edits, removes a pending item, encounters a failure and dismisses
- **THEN** focus stays on reachable controls in logical order, status and errors are announced without stale repetition and dismissal restores the invoker or a connected fallback

#### Scenario: Successful addition at high zoom
- **WHEN** long names or errors appear on a phone, tablet or desktop and an addition succeeds
- **THEN** content wraps without horizontal overflow, actions remain reachable and focus leads to the new source or its Sources control with a success announcement

### Requirement: SM08 Manage source participation
Sources SHALL show applicable name, type, inclusion, status, permitted counts, known freshness, details and recovery actions. It MUST distinguish exclusion, local discard and authorized withdrawal and enforce search scope before ranking.

#### Scenario: Narrow search with no support
- **WHEN** the operator searches only one source and the answer exists solely in another
- **THEN** the result indicates insufficient evidence with no unrelated citation, and only an explicit scope change can include the other evidence

#### Scenario: Lose a target
- **WHEN** a scoped source is excluded, discarded, suspended or withdrawn and another source takes its name or position
- **THEN** the old scope cannot silently target the replacement or broaden search, and discarded, suspended or withdrawn evidence is unusable
- **AND** re-inclusion requires the same still-authorized source or a fresh explicit selection

#### Scenario: Preserve the right history
- **WHEN** an ordinary document is deselected while its prior answer is still authorized
- **THEN** it stops contributing to new queries and the prior answer remains available
- **AND** deselecting a folder clears prior answers under the folder rules, while loss of authority always invalidates affected evidence

#### Scenario: Refresh an existing collection
- **WHEN** the warned replacement picker is dismissed before selection
- **THEN** the old collection remains available
- **AND** once a replacement arrives the prior snapshot is suspended even if review is cancelled, with re-selection, diff review and explicit approval required for recovery

#### Scenario: Remove from context
- **WHEN** the operator excludes a source
- **THEN** it stops participating without deleting original data or withdrawing a grant, and a separate confirmed withdrawal is offered only with current authority

### Requirement: SM09 Respect the workspace boundary
The workspace SHALL give consistent type guidance according to current capabilities. It MUST preserve separately authorized operator actions, private browser drafts and read-only agent interfaces. Unsupported connectors MUST stay inactive.

#### Scenario: Review paired roots
- **WHEN** a paired session offers search only or review of one or more approved roots
- **THEN** the chooser cannot trigger preview, imply single-root approval or offer browser uploads
- **AND** existing authorized review remains separately reachable with a pruning warning and visible distinction between pinned revisions, checkout state and unknown information

#### Scenario: Database and website are unavailable
- **WHEN** a user inspects Database or Website in ordinary Nexus
- **THEN** no credentials, host or URL are solicited, no destination is probed and the reason for unavailability is visible

#### Scenario: Inspect a synthetic profile
- **WHEN** the exclusive synthetic workspace is supplied and a permitted test is explicitly requested in its existing workflow
- **THEN** the simulation is clearly identified and the test neither activates a source nor implies live connectivity, count permission or other access

#### Scenario: Attempt cross-session retrieval
- **WHEN** the tab reloads, the pairing expires or an agent requests a browser-only source
- **THEN** no browser import, grant or evidence crosses that boundary and independently authorized sources keep their existing behavior
