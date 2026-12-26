# Local PostgreSQL authority

## Purpose

Qualify a single evaluation session for a trusted PostgreSQL observation without granting a browser, agent or source reader administrative authority.

## ADDED Requirements

### Requirement: PA01 Bind an approved launch

The controller SHALL verify a separately approved profile, operator, runtime, target, projection, role, credential revision, policy and finite budgets before granting a capability. It MUST deny incomplete, ambiguous, stale or substituted inputs.

#### Scenario: Confirm one trusted scope
- **WHEN** the approved runner resolves a current alias for its authenticated principal
- **THEN** it returns only the safe confirmation details and binds a fresh session to exactly one scope after confirmation without reading source rows

#### Scenario: Reject substituted authority
- **WHEN** an alias, pin, executable, profile, role or approval is missing, changed or supplied solely by the requester
- **THEN** no pairing, reader, credential resolution or source connection occurs

#### Scenario: Consume a preflight permit before staging
- **WHEN** the custodian authenticates the confirmed operator, single scope, protected pins, current approval and enforceable limits
- **THEN** one durable reservation consumes the permit before staging and only its bound controller can enter inspection once

#### Scenario: Refuse a replay or uncertain reservation
- **WHEN** a second client races, a used permit returns after restart or current custody or operator proof is unavailable
- **THEN** the supervisor refuses the attempt before staging and preserves every unresolved claim

#### Scenario: Verify a local launch without a relay
- **WHEN** the protected initiator receives a fresh permit for one native host and locally authenticated operator
- **THEN** the supervisor MUST verify all four independent role bindings at their boundaries and reject legacy permits, impersonation or unknown limits before affected work
- **AND** loss of the initiator or its verified guardian receipt blocks acceptance across restart

### Requirement: PA02 Enforce current authority per transfer

The controller MUST intersect the immutable ceiling with current scoped permissions at each boundary and after waits. It SHALL fence old generations on revocation, rotation, expiry or loss of proof.

#### Scenario: Separate scanning and disclosure
- **WHEN** the operator may display a sample but the worker cannot scan the complete bounded projection
- **THEN** no observation starts and no content, totals or comparison metadata cross the boundary

#### Scenario: Limit a permitted sample
- **WHEN** successive short-lived workers service new reviews or pages without count rights
- **THEN** cumulative sample limits hold for the session, no fourth distinct row or exact total reaches the parent and no unsampled cell leaves the worker

#### Scenario: Revoke after dispatch
- **WHEN** policy, mapping, credential revision or freshness changes during a wait or before release
- **THEN** the previous decision cannot authorize transfer or reuse and a new grant cannot revive old handles

### Requirement: PA03 Commit admission and mutation evidence

The controller SHALL durably admit each protected transfer to its intended audience before delivery. It MUST commit each governed mutation and its audit together in a separate control database, enforce unique operation bindings and keep denial reporting bounded.

#### Scenario: Admit one recipient
- **WHEN** a permitted observation proceeds from worker to parent and subsequently to browser
- **THEN** every recipient has a distinct prior committed admission and neither replay nor audience substitution can authorize delivery

#### Scenario: Reject an unaudited mutation
- **WHEN** an audit insert, generation compare or budget charge fails
- **THEN** the transaction rolls back, no source content is released and no new generation becomes usable

#### Scenario: Lose a commit acknowledgment
- **WHEN** a publication or retirement outcome becomes uncertain
- **THEN** local access stays denied, recovery checks the durable outcome without replay and a restart cannot recover discarded session data

### Requirement: PA04 Authenticate the private destination

The fixture SHALL verify an approved socket policy, exact server, cluster, database and login before a protected query. It MUST resolve only current synthetic credentials privately and MUST prohibit ambient authentication, public exposure, fallback and silent transport downgrade.

#### Scenario: Connect to the witnessed fixture
- **WHEN** the owners approve socket-only operation and the server process, private path, authentication method, identity and role all match
- **THEN** the observer confirms the intended backend and absence of a TCP listener for the trial

#### Scenario: Fail before data access
- **WHEN** TLS is required, the endpoint is substituted, peer checks fail, trust authentication is attempted or a default could redirect access
- **THEN** the fixture refuses qualification without any alternate connection or protected query

#### Scenario: Rotate a reference
- **WHEN** an in-flight credential is retired and the replacement cannot be verified
- **THEN** new dispatch and late release are denied, the old revision stays fenced and no secret reaches diagnostics

#### Scenario: Verify inactive artifacts
- **WHEN** the preflight inspects the approved protected projection
- **THEN** it verifies every member and host map without executing candidate code, opening a connection or starting a cluster and rejects any substitution or unapproved load

### Requirement: PA05 Prove independent row and field enforcement

The fixture MUST limit each reader to one approved view projection. It SHALL enforce the authenticated tenant through forced RLS with distinct owners and no base access, inherited elevation or role substitution.

#### Scenario: Resolve overlapping keys
- **WHEN** both readers independently inspect the same native key under the approved view
- **THEN** only their respective seeded bytes are visible, hidden fields remain inaccessible and the processing key is absent from user output

#### Scenario: Detect excess privileges
- **WHEN** a role, PUBLIC grant, policy, owner, dependency or function enables broader access
- **THEN** the observer rejects qualification and the controller blocks all further reads until fresh approval

### Requirement: PA06 Parse and constrain every statement

The reader boundary SHALL admit only a fully parsed and reviewed statement with an exact approved tree, canonical representation, parameter types, operation and bounded values. It MUST verify transaction settings, trusted resolution, ordering and complete row and byte bounds before accepting results.

#### Scenario: Validate a projection
- **WHEN** an approved projection runs in a verified read-only repeatable-read transaction
- **THEN** only the reviewed fields are fetched in stable numeric key order and acceptance requires complete bounded input and confirmed rollback

#### Scenario: Reject a statement before execution
- **WHEN** a statement contains an extra command, unreviewed identifier or function, hidden token, write, lock, unapproved metadata query or wrong parameter
- **THEN** parser or allowlist rejection prevents execution and discloses no SQL text

#### Scenario: Stop on overflow
- **WHEN** the first excess row, oversized field, aggregate overflow or malformed frame appears
- **THEN** processing stops with no partial publication or continuation using the failed observation

### Requirement: PA07 Bound cancellation and disposal

The supervisor MUST apply one finite deadline across admission, observations, release and cleanup. It SHALL prioritize local withdrawal, reject late responses and require independent disposal evidence for all owned resources before retry.

#### Scenario: Interrupt an active operation
- **WHEN** a deadline, withdrawal, cancellation, disconnect or owner loss occurs during a held observation
- **THEN** disclosure stops, the operation is fenced and the observer checks the owned worker, backend, transaction and locks before reporting the result

#### Scenario: Fail to prove cleanup
- **WHEN** the worker exits without reliable closure proof or the observer is unavailable
- **THEN** cleanup remains unconfirmed, the session stays quarantined and automatic recovery is impossible

#### Scenario: Retry with authority
- **WHEN** disposal and current authority are independently confirmed and the operator explicitly retries
- **THEN** a fresh operation consumes the remaining budget without replaying prior publication or restoring withdrawn access

#### Scenario: Fence interrupted staging and uncertain cleanup
- **WHEN** staging fails, the controller disappears, a limit is reached or the observer cannot prove disposal
- **THEN** the guardian stops work, rejects late results and keeps uncertain ownership quarantined across restarts until separate independent reconciliation

#### Scenario: Accept a fresh preflight receipt
- **WHEN** the worker exits normally and the observer answers a fresh post-disposal challenge with independently measured zero occupancy
- **THEN** acceptance still requires final current authority, fresh observations, verified process exits, a durable result and acknowledged custody within budget

#### Scenario: Bound all lab connections
- **WHEN** the authorized reader, controller, fixture owner and observer each hold their single session
- **THEN** the lab MUST refuse any further SQL session and allow at most one separately approved cancel-only transport to the held reader
- **AND** uncertain closure retains the slot and prevents retry until independently reconciled

### Requirement: PA08 Hand off verifiable gate evidence

The authority evaluation SHALL produce a redacted, expiring qualification record tied to the approved artifacts and test results. It MUST keep the existing launcher unavailable and retrieval surfaces unchanged until separate source integration approval.

#### Scenario: Separate qualification from activation
- **WHEN** the lab completes successfully
- **THEN** owners can review precise scope, artifact identities, measured limits, observations and cleanup while ordinary launches still refuse the live alias

#### Scenario: Reject stale proof
- **WHEN** the evidence expires or a required input changes before source integration
- **THEN** the affected qualification is repeated before use and no report or prior checkbox authorizes dispatch
