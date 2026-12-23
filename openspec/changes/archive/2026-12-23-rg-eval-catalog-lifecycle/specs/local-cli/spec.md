## ADDED Requirements

### Requirement: Inspect a selected local grant

The operator CLI SHALL expose only approved source metadata for one explicitly named local catalog. It MUST distinguish grant validity, source kind, commitment, file availability and index integrity under existing limits.

#### Scenario: Inspect current and historical pins

- **WHEN** the operator checks a pinned catalog before and after HEAD advances
- **THEN** the operator sees the full reviewed revision, whether it matches HEAD, and that uncommitted edits are outside the pin
- **AND** the older pin remains usable if still authorized and verifiable, including when intentionally selected

#### Scenario: Distinguish working bytes

- **WHEN** an explicitly authorized live file differs from its independently approved current Git blob
- **THEN** inspection identifies the byte difference without conflating working changes with committed evidence
- **AND** Git-only grants never read the working copy or claim a clean checkout

#### Scenario: Inspect live inputs and damaged indexes

- **WHEN** an authorized file is live or a selected Git object or companion cannot be verified
- **THEN** the check distinguishes live reads from pinned reads and withholds repository readiness on incomplete validation
- **AND** no model is loaded and existing authorized explicit-ID behavior is preserved

#### Scenario: Refuse unauthorized discovery

- **WHEN** the caller supplies no selection, a directory, unsafe link, principal override or inaccessible grant
- **THEN** no inventory, private path, principal, content or existence detail is disclosed and no grant changes

### Requirement: Preview a replacement selection

The operator SHALL be able to compare a complete explicit Git selection against the selected authorized grant before publication. Preview MUST NOT grant access.

#### Scenario: Compare snapshots with unchanged names

- **WHEN** the proposed commit adds, edits, excludes, renames or deletes files, including an edit of identical length
- **THEN** the operator can reconcile added, changed, removed, unchanged and skipped entries against the two selections
- **AND** a new scope requires fresh approval of the exact pin, rules and output even if unchanged counts can be reused

#### Scenario: Empty or unverified proposal

- **WHEN** no eligible files remain after a verified comparison
- **THEN** withdrawal remains available without publishing an empty replacement
- **AND** a failed, unmatched, stale or timed-out comparison cannot be treated as an empty selection or as authorization

### Requirement: Withdraw a reviewed agent path before replacement

Only a local operator SHALL be able to withdraw a selected active grant through a distinct confirmed operation. Ordinary publication MUST preserve previous grants. The supported single-writer workflow MUST leave the old path absent through interruption, retry and recovery, require fresh destinations and warn that manual restoration can revive readers.

#### Scenario: Retire while a request is running

- **WHEN** a confirmed withdrawal moves the active catalog before an in-flight hit or miss completes its final grant check
- **THEN** the reader refuses without evidence, stale claims or a valid empty result
- **AND** later queries and discovery through the retired reader remain denied while a separately approved browser grant is unaffected

#### Scenario: Refuse an unsafe operation

- **WHEN** confirmation is absent, the catalog contains relative references, protection is uncertain, the selected identity changed, the destination exists or another writer holds the operation
- **THEN** the attempted mutation writes no grant, overwrites nothing and reports a safe refusal, conflict or preview

#### Scenario: Interrupt and repeat

- **WHEN** a withdrawal is repeated or interrupted before or after moving the active file, including a failure moving the companion
- **THEN** the operator can determine which path remains usable without undoing revocation, moving a replacement or creating duplicate grants
- **AND** a failed or cancelled rebuild leaves no partial usable grant and retry requires a verified preview and explicit approval

#### Scenario: Publish and check new evidence

- **WHEN** the operator publishes the reviewed replacement to a fresh destination and explicitly starts new approved readers
- **THEN** the incremental result equals a clean build and preserved evidence matches the new pin, source hash, line and byte range
- **AND** removed content is absent, a valid miss yields no claims, and old paths remain unavailable

#### Scenario: Preserve automation and read-only clients

- **WHEN** an operator uses redirected input or requests JSON, or an agent tries a management operation
- **THEN** the operator receives the documented bounded result or safe error without a prompt, and HTTP query, Python and MCP expose no new authority
