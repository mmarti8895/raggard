# Planning change impact

The change defines architecture and tasks and renames the product in the two PRDs. It adds no production application, migration, container, deployment or runtime dependency.

The safety fact is that the approved functional PRD text remains identical after the explicit product-name transformation. `source-manifest.json` records original and normalized SHA-256 values. Exact original bytes are retained under `source-original/`. `scripts/verify_planning.py` verifies their original hashes, reapplies the explicit name transformation, compares the resulting bytes with both current PRDs and checks their normalized hashes. This does not prove that a future implementation meets the requirements.

Downstream contracts affected by naming are the proposed Python package, CLI examples and node manifest namespace. No implemented legacy package or deployed consumer was found in this checkout. Unknown external consumers would require a separate compatibility decision before release.

The largest design risks are current-policy races, transformed-data leaks, budget reservations after ambiguous provider outcomes, stale approvals after wait/restore and platform adapters bypassing broker controls. The contracts specify defenses, but runtime safety remains unproven. Each needs real backend/concurrency/adversarial tests before implementation can be called complete.

The planning validator checks requirement IDs, test identities, task references, acyclic ordering, dependency mirror, required artifacts and source preservation. Its mutation tests must reject missing requirements, unknown references, dependency cycles and unsupported completion claims. Independent review checks semantics that static validation cannot establish. No benchmark or product test success is claimed.
