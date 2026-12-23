# Review a PostgreSQL source in the local workspace

## Why

Operators can already inspect file evidence, but answering a question about a database record still requires an export that can lose identity, permission context and freshness. Roadmap step 4 should let an operator find the right record, verify its origin and withdraw access in one session.

## What Changes

- Offer an optional paired mode for one named, preapproved PostgreSQL profile. Show a connection test, authorized schema and table labels, eligible read-only views and permitted fields. Every table choice resolves to an approved view under FR-06.
- Let the operator preview a bounded sample, approve the exact projection, search it locally and open a verified field citation. Provide a separately permitted exact count of visible records.
- Recheck the complete bounded selection before disclosure. Show snapshot age and changes. Reuse unchanged index entries within the session. Support cancellation, explicit retry and immediate local withdrawal.
- Deliver the interaction first with synthetic records injected by tests. Require separate permission and actual database proof for the live path. A fixture cannot establish PostgreSQL security.

## Capabilities

### New Capabilities

- `nexus-postgresql-source` covers paired operator access, record evidence and refresh of a bounded approved view.

### Modified Capabilities

None. Existing file, CLI, bridge and agent requirements remain in force. The optional launcher argument and versioned paired contract need explicit approval before implementation.

## Impact

Extend the existing Nexus workspace and local launcher. Reuse the lexical engine and source review patterns. Keep the external reader separate from the internal Raggard database and from public SQL, agent and production endpoints. No storage migration, new service, automatic grant, password form, model, persistent index or dependency change is proposed for the offline slice.

See [design](design.md), [interfaces and walkthrough](interfaces.md), [acceptance scenarios](specs/nexus-postgresql-source/spec.md), [ordered tasks](tasks.md), [verification](verification.md) and [review gates](review.md). This proposal leaves the Phase 0 holds in place.
