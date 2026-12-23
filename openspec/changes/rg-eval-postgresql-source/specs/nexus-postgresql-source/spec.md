# PostgreSQL source evaluation

## Purpose

Let one paired operator review a bounded read-only PostgreSQL view and verify record evidence throughout a temporary session.

## ADDED Requirements

### Requirement: PG01 Select a named source in a private session
The operator SHALL select one reviewed PostgreSQL profile in an exclusive paired workspace. A name MUST convey no authority. The workspace MUST reject mixed modes, unsafe destinations, ambiguous input and missing trusted configuration before database access.

#### Scenario: Start a private session
- **WHEN** an operator confirms a permitted profile in a private terminal and pairs once
- **THEN** the UI identifies the profile by safe label, requests a bounded display name and shows the lifetime, read-only mode and disabled generation

#### Scenario: Reject a substituted destination
- **WHEN** a caller supplies a URI, password, path, arbitrary address, model, file root, duplicate option or redirected input
- **THEN** startup fails without prompting for a credential, creating a grant or opening a database connection

#### Scenario: Require live prerequisites
- **WHEN** a real profile lacks proven current authority, durable audit, approved driver or destination controls
- **THEN** the operation is unavailable before connection and no simulated success is returned

### Requirement: PG02 Check availability and discover authorized objects
The workspace SHALL separate availability, metadata discovery, sample access and activation. It MUST return only labels currently authorized by both policy and the database. It MUST conceal unapproved objects and credentials.

#### Scenario: Test the connection only
- **WHEN** the operator explicitly tests an approved connection
- **THEN** the workspace reports a bounded outcome and observation time, closes the connection and neither samples nor indexes rows

#### Scenario: Choose a table through a view
- **WHEN** the operator selects an eligible schema and a permitted table label
- **THEN** only its approved read-only views and permitted column combinations appear with required identity processing explained

#### Scenario: Handle empty discovery
- **WHEN** the authorized set is empty
- **THEN** the workspace offers review of permissions with no names, reads or fallback

#### Scenario: Reject forged scope
- **WHEN** a caller supplies unknown view or column IDs, SQL, an unauthorized operation or an unapproved direct table
- **THEN** the workspace refuses without disclosing existence or dispatching a data read

### Requirement: PG03 Enforce read-only bounded observations
Every observation MUST use a pinned destination, least-privilege role, current row and field policy, approved parsed statements, bound values, timeouts and complete size bounds. Only a consistent complete permitted projection SHALL be eligible for release.

#### Scenario: Enforce independent database permissions
- **WHEN** a tenant reads a reviewed view containing overlapping native IDs across tenants
- **THEN** the database limits the effective rows and fields before transfer and changing an excluded row cannot affect counts, ranking, traces or evidence

#### Scenario: Reject unsafe plans and privilege drift
- **WHEN** a plan includes a write, unsafe function or unknown dependency, or role, owner or row controls exceed policy
- **THEN** admission fails closed before sampling and any existing authorization is invalidated

#### Scenario: Reject incomplete or oversized input
- **WHEN** a row beyond the ceiling, unsupported type, duplicate key, oversized value or interrupted page is observed
- **THEN** no partial sample, count, published index or successful freshness claim is returned

#### Scenario: Read coherent pages
- **WHEN** an authorized operator requests another bounded page after an external edit
- **THEN** the old page handle is stale and no mixed snapshot is displayed

### Requirement: PG04 Review and approve the exact projection
The workspace SHALL provide a separately authorized bounded sample and require explicit single-use approval for session indexing. It MUST bind the review to the exact current scope, operation and snapshot.

#### Scenario: Inspect a sample
- **WHEN** an operator requests preview of permitted fields
- **THEN** the UI shows only authorized sample fields, totals where permitted, observation time, limits, audience and the next approval action without publishing

#### Scenario: Reject inadequate scan permission
- **WHEN** sample disclosure is allowed but the worker lacks authority to fingerprint the full visible projection
- **THEN** preview stops before dispatch and no row or comparison metadata reaches the parent

#### Scenario: Confirm an unchanged review
- **WHEN** the operator approves a complete current review with separate indexing rights
- **THEN** exactly one session source becomes active and no persistent copy or agent permission is created

#### Scenario: Invalidate a review
- **WHEN** the scope, name, credential version, snapshot or authority changes, a review is replayed or admission fails
- **THEN** approval is refused, pending content is cleared and a new authorized review is required

### Requirement: PG05 Search records and verify citations
The workspace SHALL rank only current authorized fields within the selected source and bind each result to its original approved record, field, byte range, revision and observation. A citation MUST be revalidated independently of rank.

#### Scenario: Inspect a matching field
- **WHEN** a scoped query matches a passage after multibyte text
- **THEN** the citation resolves to the original authorized field slice with safe row identity, view, source, version and time

#### Scenario: Return no evidence
- **WHEN** a valid search has no matches or the approved projection is empty
- **THEN** the workspace reports insufficient_evidence with no claims, citations or synthesized answer

#### Scenario: Reject stale evidence
- **WHEN** a nonwinning row changes, an old handle is replayed after replacement or the current role loses access
- **THEN** search and citation reuse stop without returning earlier content or substituting the current result at the same rank

### Requirement: PG06 Compute an attributable exact count
A count SHALL require separate permission and cover the complete current visible row set. It MUST bind its typed result to the operation, input scope and observation independently of search matches.

#### Scenario: Count without ranking
- **WHEN** a permitted count runs on three visible records with one lexical hit
- **THEN** the result is three with verifiable input and output provenance

#### Scenario: Count an empty projection
- **WHEN** the verified authorized set is empty and count is permitted
- **THEN** the result is zero with evidence of a complete read

#### Scenario: Deny unsupported computation
- **WHEN** a caller lacks count permission or requests free-form calculation, model dispatch or SQL
- **THEN** no result or hidden cardinality is returned

### Requirement: PG07 Refresh using stable identities
The workspace SHALL show snapshot freshness and preview the complete authorized difference. It MUST publish an explicitly confirmed refresh atomically, reuse only verified unchanged entries and invalidate all earlier evidence.

#### Scenario: Review a change set
- **WHEN** one record changes without changing length, one appears, one disappears and one remains unchanged under stable policy
- **THEN** the permitted preview reports one of each and describes absence only as no longer visible

#### Scenario: Publish the replacement
- **WHEN** the operator confirms an unchanged refresh review
- **THEN** only new or modified content is reindexed, missing entries are dropped and every old page, count and citation is unusable

#### Scenario: Quarantine incompatible drift
- **WHEN** key stability, authorization, schema, mapping or credential identity can no longer be verified
- **THEN** the workspace blocks reads and requires a new authorized review without silently widening scope

### Requirement: PG08 Cancel work and recover safely
Cancellation, timeout, interruption or invalid worker completion MUST stop release and discard staging. Retry SHALL require verified cleanup and new admission within unchanged limits.

#### Scenario: Interrupt an operation
- **WHEN** an operator cancels during preview, search or refresh or a deadline expires
- **THEN** the worker and transaction are stopped, late results are rejected and the UI reports the actual outcome

#### Scenario: Verify cleanup
- **WHEN** a worker returns extra output, exits unsuccessfully or closure cannot be confirmed
- **THEN** no result is trusted and retry stays blocked while cleanup is uncertain

#### Scenario: Retry explicitly
- **WHEN** cleanup is proven and the operator retries with current authority
- **THEN** a fresh bounded observation and any required new approval precede release with no duplicate publication

### Requirement: PG09 Withdraw even during work
Withdrawal, expiry or known loss of access MUST immediately deny local reads and invalidate all session evidence before cleanup. The workspace SHALL distinguish local clearing from confirmed retirement.

#### Scenario: Withdraw while busy
- **WHEN** the operator withdraws between retrieval and release
- **THEN** the action remains reachable, pending work cannot publish and subsequent reads and citations fail

#### Scenario: Lose acknowledgment
- **WHEN** withdrawal cannot be durably recorded or the connection breaks
- **THEN** the UI clears content, reports unconfirmed withdrawal and offers a safe status check without automatic restoration

#### Scenario: End the session
- **WHEN** the session expires, closes or restarts
- **THEN** workers and grants are disposed or flagged for follow-up and a fresh start cannot use previous handles

### Requirement: PG10 Keep the journey accessible and isolated
The workspace SHALL support keyboard and pointer use, meaningful focus, announcements and distinguishable recovery states. Existing CLI, offline browser, agent HTTP, SDK and MCP behavior MUST remain independent.

#### Scenario: Complete the journey without configuration files
- **WHEN** a first-time operator tests, selects, previews, approves, searches, inspects, refreshes and withdraws at a supported viewport
- **THEN** each action and state is understandable without color alone, with visible focus, accessible status and no clipped controls

#### Scenario: Reject cross-audience access
- **WHEN** an agent, unpaired browser or another session presents a source or evidence handle
- **THEN** it acquires no access and independent authorized file queries still return their original evidence

#### Scenario: Fail without fallback
- **WHEN** an unavailable or denied operation follows a successful search
- **THEN** the UI clears old visible and hidden evidence, gives a safe next step and never calls a model or substitutes another source
