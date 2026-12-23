# Named folder snapshots in the local browser

## Purpose

Let an operator review a folder as one tab-local source, search only its approved files and check each answer against the exact selected child snapshot.

## ADDED Requirements

### Requirement: Select one bounded folder safely

The local browser workspace SHALL offer an accessible folder choice beside the existing single-file and paste paths. It MUST inspect only the explicitly selected files, without obtaining continuing disk access. It SHALL validate all relative paths and collection identity before reading candidate content.

#### Scenario: Choose and name a nested selection

- **WHEN** the operator selects one curated folder with `north/README.md` and `south/README.md`, enters a unique name and reviews it
- **THEN** two ordered, distinct paths appear under one proposed name with file sizes and a clear tab-only lifetime
- **AND** neither child participates in retrieval before approval

#### Scenario: Reject ambiguous identity

- **WHEN** a selection has conflicting roots, missing hierarchy, traversal, absolute paths, unsafe characters, duplicate or equivalent paths, or a file and directory occupying the same path
- **THEN** the entire selection is refused before content reads, with safe corrective guidance and no silent renaming or flattening
- **AND** a blank, private or conflicting collection name cannot authorize a save or replace another source

#### Scenario: No selection or unsupported picker

- **WHEN** the picker is unavailable, denied, dismissed or returns no files
- **THEN** the operator sees the applicable limitation or unchanged state, can return to File or Paste and grants no additional access
- **AND** an existing snapshot is unchanged by dismissal before a new selection arrives

### Requirement: Review eligible files and capacity before indexing

The workspace SHALL enforce inherited privacy and existing tab limits across all sources. It MUST reconcile eligible children, bytes and exclusions, and MUST NOT publish an empty, unverified, truncated or over-budget collection.

#### Scenario: Protect excluded children

- **WHEN** a safe note is selected alongside hidden, generated, unsupported, binary, empty or private inputs
- **THEN** disallowed names are excluded before file reads and content requiring masking is excluded before indexing
- **AND** the eligible note remains reviewable and exclusions appear as bounded reason counts without exposing rejected names or text

#### Scenario: Refuse unverifiable filesystem policy

- **WHEN** the selected tree contains visible Git metadata or ignore controls, or the operator cannot establish a curated selection without links or inherited exclusions
- **THEN** the browser declines the selection before reading child content and explains the separately authorized connected-folder workflow

#### Scenario: Reconcile the real limits

- **WHEN** a selection reaches or exceeds a scan, file, storage or enabled passage limit
- **THEN** the exact boundary is accepted when every other check passes, each proposed group must fit the passage cap on its own, each stored child counts even if disabled, and an excess names the limiting budget and a safe correction
- **AND** no prefix is indexed, no unrelated content is dropped and an all-skipped selection has no confirmation action

### Requirement: Publish only an approved complete snapshot

The workspace SHALL bind confirmation to one reviewed name, complete file set, byte revision, policy and current operation. It SHALL show bounded indexing progress and support cancellation and fresh retry.

#### Scenario: Approve once and see one source

- **WHEN** the operator approves a verified preview
- **THEN** progress distinguishes queued, indexed, reused, skipped and failed files and only the completed selection becomes searchable as one named source
- **AND** the Sources list and selection controls agree on its membership and searchable state

#### Scenario: Stop interrupted work

- **WHEN** reading fails, a deadline expires, indexing is cancelled, the review changes or the operator leaves the draft
- **THEN** no partial publication occurs, late success or failure cannot change the current view, and a retry requires a fresh selection and approval
- **AND** unrelated active sources remain available and any revoked snapshot stays unavailable

### Requirement: Retrieve and cite a specific child

The workspace SHALL restrict retrieval before ranking to the approved selection. It MUST preserve existing retrieval behavior and show attributable evidence for each selected child.

#### Scenario: Search a collection exclusively

- **WHEN** the operator searches only one enabled folder with a term that also occurs elsewhere in the tab
- **THEN** only the selected collection contributes candidates, answer, diagnostics and evidence
- **AND** an insufficient configured source limit blocks the search with guidance instead of producing partial results

#### Scenario: Keep identical snapshots independent

- **WHEN** two separately named collections contain identical child paths and bytes and one is withdrawn
- **THEN** their scopes remain distinct, no earlier approval or index is borrowed across collections and the surviving collection remains searchable

#### Scenario: Check the cited bytes

- **WHEN** a result comes from a nested file with a duplicate basename, Unicode, repeated text or mixed line endings
- **THEN** opening it shows the correct collection, relative path, snapshot revision, child SHA-256, one-based line and half-open UTF-8 byte range
- **AND** slicing the reviewed bytes at that range yields exactly the displayed excerpt

#### Scenario: Distinguish a valid miss from loss of authority

- **WHEN** a valid collection search finds no match
- **THEN** no answer claim or citation is presented and the user can refine the query
- **AND** a stale, withdrawn or disabled target instead refuses the request without automatically searching other sources

### Requirement: Refresh explicitly and withdraw immediately

A collection SHALL describe the last confirmed snapshot. Refresh MUST require re-selection and explicit review. Withdrawal MUST invalidate dependent evidence and prevent reactivation through caches, earlier approvals or delayed work.

#### Scenario: Compare and incrementally refresh

- **WHEN** a new selection replaces same-length content, adds a file, removes a file and retains an unchanged file
- **THEN** the old collection stops serving results when the replacement selection arrives, and the review reports added, changed, removed, unchanged and skipped counts
- **AND** after approval only fully verified unchanged work within the same scope and policy can be reused, and results equal a clean build of the new selection

#### Scenario: Cancel refresh and recover

- **WHEN** a replacement fails or is cancelled after prior access ended, including a late reply from an identical retry
- **THEN** the prior snapshot remains unavailable, a fresh review is required and a new approval alone can publish the replacement

#### Scenario: Withdraw a collection

- **WHEN** the operator confirms removal, including during pending work or with a citation open, or the applicable policy changes
- **THEN** invalidate affected access immediately, cancel stale work and clear dependent answers, citations, history, diagnostics, hidden views and derived data
- **AND** unrelated source selections remain intact, and neither undo, policy relaxation nor reusing a name revives earlier authority

### Requirement: Keep folder management local and accessible

The browser MUST confine collection content, metadata and derived data to the current tab. It SHALL provide keyboard operation, visible focus, non-color feedback and announced state transitions on narrow and wide displays.

#### Scenario: Recover without a pointer

- **WHEN** an operator uses the keyboard to review, confirm, stop, retry, inspect a citation or remove a collection
- **THEN** the status and next safe action are accessible, focus reaches a connected control, paths wrap and stale confirmation remains unavailable

#### Scenario: Protect independent clients

- **WHEN** another tab, a paired session, a CLI or an agent client tries to use the browser collection, or the original page reloads
- **THEN** no browser-selected inventory or bytes become available through that route, no permission is inferred and independently authorized sources retain their existing behavior
- **AND** no collection data is transferred to a server, model, worker, telemetry, persistent storage or exported grant
