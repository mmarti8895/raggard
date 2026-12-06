# Owner intake for OpenSpec task 5.3

This record maps existing owner instructions to requirements and identifies contract work needed before production. It does not accept a new contract, implement a control or change the approved PRDs.

## Recorded direction

The [owner decision record](../resume-02/owner-decisions.md) requires administrator-configurable spending limits and encryption of stored and transmitted product data. The current evaluation allowance is $0. The [billing record](../resume-05/billing-status.json) remains unverified, so a new sign-in or model prompt is not authorized by this intake.

## Budget administration

Affected requirements are FR-10, CORE-015, CORE-016 and RIH-01, as recorded in the original intake. Existing [domain contracts](../../../../docs/contracts/domain.md) define shared reservations and reducing caller overrides. [ADR 0004](../../../../docs/adr/0004-budget-and-approval-clocks.md) retains consumed usage across retries and approval waits. These controls limit dispatch admission, not an absolute provider invoice.

The management interface still needs a reviewed contract for administrator roles, policy scope, units and accounting windows, validation, concurrent edits, auditing and how changed limits affect active runs. API and UI behavior must enforce the same policy. The contract must distinguish an administrator's configuration authority from a caller's ability only to reduce ceilings. Product configuration must not override the owner's current evaluation authorization.

Candidate acceptance cases for that contract review include unauthorized edits, stale revisions, concurrent reservations, zero allowance, unknown pricing, uncertain provider outcomes, retries, cancellation, lowered limits during a run and audit failure. These are proposed test cases, not tests executed or approved by this record.

## Encryption coverage

Affected requirements are GOV-01, RIH-02, CORE-017 and CORE-024, together with [SECURITY.md](../../../../SECURITY.md). Existing [database contracts](../../../../docs/contracts/database.md) and [ADR 0005](../../../../docs/adr/0005-isolation-and-secrets.md) specify encrypted secret storage, external keys and rotation. [Interface contracts](../../../../docs/contracts/interfaces.md) require TLS for remote transport. [Connector contracts](../../../../docs/contracts/connectors.md) include TLS validation and credential isolation.

Those provisions do not fully specify the owner's broader product-data requirement. The reviewed design must inventory metadata, source content, derived indexes, blobs, caches, checkpoints, audit data, exports, temporary files and backups. It must identify every applicable storage location and transport boundary, including workers and external providers. A statement that credentials are encrypted does not establish coverage for other data.

Contract and ADR work must define the deployment trust boundary, encryption mechanisms, key ownership and storage, rotation, recovery, access revocation, backup/key separation, certificate validation and failures when required protection is unavailable. Choose maintained cryptographic components through dependency governance. No cipher, key service, deployment profile or local-transport exception is selected here.

Candidate acceptance cases include unauthorized key access, rotation and recovery, protected backup restore, invalid or expired certificates, rejected plaintext transport where prohibited, missing-key failure and absence of sensitive plaintext in ordinary configuration or logs. Each case needs a bounded synthetic fixture and observed storage or transport evidence. This record provides no encryption certification.

## Required approval and traceability work

The architect owns a proposed contract/ADR revision and change-impact analysis. Security reviews coverage and key/transport boundaries. Backend and frontend owners define the shared budget-admin contract. Test engineering maps approved cases to verifiable tests. The owner resolves deployment and policy choices and accepts any required requirement revisions under the existing gates.

Record accepted additions in the canonical requirement inventory and RTM through the repository's review process while preserving PRD source snapshots. Do not manufacture new requirement identifiers or silently rewrite existing criteria. RG-GATE-IMPLEMENT remains closed pending its existing prerequisites and explicit owner acceptance.

Task 5.3 can complete when this mapping and remaining approval work are independently reviewed. Implementation of the controls and approval of their contracts remain separate outstanding work.
