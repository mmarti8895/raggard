# Authorize a local PostgreSQL source trial

## Why

An operator can review synthetic notes today. The launcher refuses a live alias because a browser session cannot establish permission to read a database. The [prerequisite review](../rg-eval-postgresql-source/evidence/prerequisites/live-gates.md) also found that earlier fixtures grant base reads. Reusing those permissions would violate [FR-06](../../../PRD.md#L109).

## What Changes

- Establish which current decisions, admission receipts and cancellation proofs a single evaluation session must present before any protected transfer.
- Qualify one disposable two-tenant fixture on one independently administered local Ubuntu 24.04 host using separately requalified PostgreSQL artifacts, independently of the future reader. Keep audit and profile state outside the source database.
- Give the operator an explicit transport decision and the team a testable handoff to [source tasks 3.1–3.3](../rg-eval-postgresql-source/tasks.md). This change supplies their prerequisites only. The launcher stays unavailable until separately approved source integration.

## Capabilities

### New Capabilities

- `nexus-postgresql-authority` covers the private decision, admission and fixture qualification boundary for the local evaluation.

### Modified Capabilities

None. The source proposal stays sealed. Review the [integration scope](review.md) before editing shared files.

## Impact

The first increment works offline with inert records and controlled clocks. Later increments require owner consent for a disposable control database, restricted accounts, synthetic credentials, qualified dependencies, private sockets, test interruptions and disposal. No new public requests, production roles, persistent source catalog, service, model or agent permission. Preserve [Phase 0 holds](../../../docs/phase0/PRODUCTION_READINESS.md).

Read the [design](design.md), [requirements](specs/nexus-postgresql-authority/spec.md), [dependency evidence](dependencies.md), [tasks](tasks.md), [verification](verification.md) and [review decisions](review.md).
