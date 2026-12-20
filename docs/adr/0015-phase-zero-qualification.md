# 0015 Phase 0 qualification choices

On 20 December 2026 the owner selected A for all eight visible questions. This decision extends local engineering under [0014](0014-phase-zero-tracks.md). It supersedes the private-only development limit for the contract work below. It grants no production acceptance, distribution or deployment. Formal sign-off still requires the reviewed digest, approver and time.

1. Implement the [documented v1 interfaces](../contracts/interfaces.md) and domain records, a Python 3.12 candidate lock, build and CI. Keep the existing Nexus clients and grant checks intact. Distinguish the documented surface from operations enabled by a running adapter.
2. Target Docker Compose first. Review pinned Linux images and bundled wheels, PostgreSQL, pgvector and supporting libraries. Account for all layers, source delivery and notices before redistribution.
3. Use a local OpenID Connect issuer. Bind API access tokens to the intended resource, issuer and expiry. Keep human sessions, agent principals and admin decisions separate. Use synthetic identities for local tests. No external sign-in or trust in caller-supplied identity.
4. Use PostgreSQL for versioned workflow handoff. Recheck live grants and reconcile receipts and budgets before resume. Block uncertain writes and roll back incomplete transfer. Retain the original checkpoint on failure.
5. Prepare a disposable Linux VM with explicit resource and network restrictions. Require independent review and exact inputs before worker execution. Keep caching, recursion and the previously rejected experiment disabled.
6. Prepare and independently review an alternative development protocol on the current machine. Preserve reference Linux, 8 vCPUs, 32 GiB and SSD requirements and all scoring thresholds.
7. Generate a synthetic dataset, expected evidence and automated scoring. The owner reviews the package. Two human reviewers still label and adjudicate the required sample before a freeze.
8. Keep paid spend at $0. Use only qualified offline assets. Retain the billing hold and prior revoked authorization. No hosted prompts or sign-in.

The [execution register](../phase0/execution/parallel-tracks.md) maps the parent tasks. Foundation work depends on architecture approval for local engineering and still depends on RG-GATE-IMPLEMENT for production. Qualification preparation follows dependency recovery 1.1. Neither preparation nor an isolated proof substitutes for the platform or runtime comparisons. Revert a candidate by disabling its local adapter and retaining the previous verified profile.
