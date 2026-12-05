# ADR 0003. Immutable configuration and current authority

Status: proposed. Sources: FR-03/08/10/13, SCN-02/03/04/06, WF-02 and GOV-01.

Pin configuration, never permission. Run snapshots preserve node/version/hash, bindings, initial policy revision, model configuration and source snapshots. Every sensitive operation checks the current policy and source state. A signed package or capability handle cannot override a revocation.

Revocation linearizes at its committed denying state. Backend access and result emission recheck current state. A read admitted earlier can finish, but its output is withheld if authorization is gone. Streaming checks each batch. Already transmitted content cannot be recalled.

Compile a fresh immutable context envelope per node attempt. Separate trusted configuration from untrusted task/evidence/predecessor data. Never share provider conversation IDs across isolation domains. Mandatory policy must fit intact or compilation fails. Generic execution loads no node instructions.

Attach source dependencies to transformed outputs. Without field-level provenance, use the union for the whole result and withhold it if any source becomes inaccessible. Rejected alternatives are prompt-only permission enforcement, long-lived self-authorizing grants and citation-only redaction.

Verification requires 1,000 adversarial isolation cases, zero unauthorized dispatch/disclosure, current-policy races and unchanged deterministic generic route/evidence/envelope hashes. No runtime proof exists in Phase 0 planning.
