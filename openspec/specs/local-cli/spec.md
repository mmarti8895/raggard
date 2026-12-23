# local-cli Specification

## Purpose

Give people a guided way to open Raggard, search approved files and check proposed requests without writing shell scripts or JSON.

## Requirements

### Requirement: Start from a checkout

The CLI SHALL offer equivalent Windows and Linux launchers, help, a guided terminal menu and explicit subcommands. It MUST resolve user paths relative to the caller and keep optional dependencies out of basic startup.

#### Scenario: First use with Node alone

- **WHEN** a user runs the launcher in a terminal with Node 24 and no installed project packages
- **THEN** the menu offers browser, workspace, search, catalog, validation and setup choices
- **AND** choosing the basic browser starts the existing loopback page and prints its address without launching a desktop application, installing packages or accessing local projects

#### Scenario: Redirected input or missing arguments

- **WHEN** the caller has no interactive terminal or requests JSON
- **THEN** the CLI never prompts or waits for input
- **AND** a bare launch prints help while incomplete commands return exit 2 without side effects

#### Scenario: Cancel a choice

- **WHEN** a user backs out of a prompt or cancels before confirming
- **THEN** no install, grant, catalog, listener or model request results from that choice

### Requirement: Check and prepare local prerequisites

The CLI SHALL report readiness per local feature and install only locked project dependencies after explicit consent. It MUST preserve existing environments, source files, lockfiles and global settings.

#### Scenario: Missing optional tools

- **WHEN** a user runs `doctor` with no Python environment or local models
- **THEN** it lists available features and the next step for each missing prerequisite without downloading files, reading source contents or calling a provider
- **AND** it distinguishes local readiness from production approval

#### Scenario: Run setup from another project

- **WHEN** the user invokes the launcher from an unrelated project with its own environment and lockfiles
- **THEN** setup targets only the Raggard checkout and refuses unsafe redirects
- **AND** the unrelated project and its dependencies remain unchanged

#### Scenario: Prepare and repeat setup

- **WHEN** a user confirms `setup` for Nexus or `setup --checks` for the validator and then repeats it
- **THEN** a fresh installation uses the relevant lockfile and a healthy repeat makes no changes or downloads
- **AND** a failed, interrupted or conflicting setup reports recovery instructions without claiming readiness or replacing an existing environment

### Requirement: Validate a request without submitting it

The CLI SHALL map guided answers and named arguments to the existing v1 validator. Successful human output MUST say that nothing was sent. JSON output SHALL preserve the existing validation metadata without an extra message. The command MUST NOT read selected sources, submit a request, run a node or contact a model.

#### Scenario: Check the README query

- **WHEN** a user runs `check query "Where is token redaction implemented?" --source repo-123`
- **THEN** the validator checks the question and the single source ID and reports `POST /v1/query` with exit 0
- **AND** the output contains no request text, answer or run receipt

#### Scenario: Check the README node example

- **WHEN** a user runs `check node run security.threat-analysis --version 1.2.0 --input event_id=evt-123`
- **THEN** the validator receives the exact node ID, version and string field and reports `POST /v1/nodes/{id}/runs` with exit 0

#### Scenario: Check without command syntax

- **WHEN** the user chooses either example in the guided menu and answers its prompts
- **THEN** the CLI submits the same input to the local validator as the equivalent flags and returns to the menu
- **AND** no prompt requires JSON, a shell pipeline or a combined key and value string

#### Scenario: Reject invalid input

- **WHEN** a caller supplies duplicate keys, malformed fields, unknown switches, identity overrides or a payload over 65,536 bytes
- **THEN** the command returns exit 2 with a safe explanation and no dispatch

#### Scenario: Missing validator

- **WHEN** the user submits valid arguments without the validator installed
- **THEN** the CLI returns exit 4 and names the setup command

### Requirement: Search an explicit agent catalog

The CLI SHALL run `query` against an operator-selected local catalog. It MUST preserve the existing selection limits, ranking rules, authorization, provenance and warnings.

#### Scenario: Live query with evidence

- **WHEN** the user runs `query "RAGFlow" --catalog nexus/example.json --source requirements` in the checkout
- **THEN** the user sees actual passages and line references from the approved requirements document without starting an HTTP server
- **AND** JSON mode returns the equivalent Nexus result including evidence, route, warnings and status

#### Scenario: Choose a supported search

- **WHEN** the user chooses 1 to 20 unique IDs or an indexed repository of up to 128 files
- **THEN** explicit selection supports existing search modes or code navigation, and repository selection supports keyword or optional hybrid ranking
- **AND** mixed selectors, unsupported combinations and excess IDs fail without widening access

#### Scenario: Preserve uncertainty and authority

- **WHEN** no passage matches, a grant changes, or requested semantic ranking becomes unavailable
- **THEN** no match preserves `insufficient_evidence`, a revoked or hidden source returns no evidence, and an explicit semantic request fails closed
- **AND** only repository hybrid search may use its existing, clearly reported keyword fallback

### Requirement: Prepare a reviewed agent catalog

The CLI SHALL preview Git selections, disclose that preview reads files, and publish only a deliberate, commit-pinned selection to a new private destination. Browser grants MUST NOT confer agent permissions.

#### Scenario: Preview and save

- **WHEN** an operator chooses a checkout and literal include or exclude paths
- **THEN** the preview shows the full commit, eligible files, IDs, skips and applicable index counts without writing a catalog
- **AND** interactive confirmation or an explicit full commit and output path saves the reviewed selection without requiring the user to author JSON

#### Scenario: Change or conflict during publication

- **WHEN** the approved selection cannot be reproduced, a destination already exists or publication fails
- **THEN** the operation leaves no new partial catalog or index and preserves existing grants
- **AND** refresh can reuse unchanged work and reports that previous catalogs remain active

### Requirement: Connect a private workspace

The CLI SHALL support a folder, a pinned Git checkout or both. It MUST preserve the existing root checks, private pairing, 15-minute lifetime, loopback restrictions and separate browser confirmations.

#### Scenario: Review two sources

- **WHEN** a user confirms disjoint roots after seeing the Git commit and preview warning
- **THEN** the launcher creates a private temporary grant outside both roots and displays a pairing code only on the interactive terminal
- **AND** the browser still requires preview and confirmation before indexing

#### Scenario: Use a prepared local model

- **WHEN** a user explicitly selects an available search method and an approved local generator port
- **THEN** workspace controls permit review of excerpts and a separate Ask action
- **AND** the launcher never sends source text to a model, silently enables a generator or switches providers

#### Scenario: Fail safely before launch

- **WHEN** roots overlap, the terminal is redirected or the launcher cannot protect a grant
- **THEN** launch fails without printing a pairing code or leaving an active listener

#### Scenario: Release an owned session

- **WHEN** the user selects Close session, cancels the launcher, or the workspace expires, detects revocation or fails to start
- **THEN** the launcher lets any close response finish within a bounded wait and releases its listener and temporary grant exactly once
- **AND** a connection to the former port fails and the original user files remain intact

### Requirement: Preserve automation and existing clients

The CLI SHALL support help per command, human-readable output and `--json` for doctor, catalog, query and check. Existing client commands MUST remain compatible.

#### Scenario: Script output and diagnostics

- **WHEN** a script requests JSON
- **THEN** success yields one result on stdout and errors yield safe diagnostics on stderr with no partial result
- **AND** exit codes distinguish success (0), invalid input (2), denied or hidden sources (3), unavailable tools (4), partial work (5) and conflict (6) where applicable

#### Scenario: Private inputs and existing commands

- **WHEN** a user enters a question interactively or runs an existing command
- **THEN** prompts do not persist private input or echo it in diagnostics, terminal control characters in source text are escaped, and credential flags are rejected
- **AND** the existing validator, browser launchers and evaluation clients retain their input formats and behavior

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
