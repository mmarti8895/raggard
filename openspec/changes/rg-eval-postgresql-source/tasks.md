# Tasks

Approve the [review baseline](review.md) before Prompt D. Each ID inherits the commands, required red case, acceptance evidence and independent reviewer in [verification](verification.md). Paths below start at nexus unless qualified. Use tests/postgres.test.mjs for each new Node behavior and tests/cli-workspace.test.mjs for launcher coverage. Lead owns shared integration, README, paired OpenAPI and evidence. Serialize shared-file changes. Keep the [spec](specs/nexus-postgresql-source/spec.md), [design](design.md) and [interface](interfaces.md) fixed. Check a task only after all its applicable gates pass.

## 1. Establish the synthetic boundary

- [x] 1.1 PG01, PG10. After offline approval, isolate the exclusive launcher branch in cli-workspace.mjs and its help. Verify U and P reject mixed, redirected and unapproved startup and preserve legacy launchers.
- [x] 1.2 PG01, PG09. After 1.1, scope the versioned session and exact request decoder in connected.mjs and workspace-openapi.json. Verify U against pairing, expiry, replay, foreign sessions and invalid requests before dispatch.
- [x] 1.3 PG02, PG03. After 1.2, add a test-injected synthetic reader and decision boundary in tests/postgres-fixture.mjs and postgres.mjs. Verify U against discovery, denied fields, unsupported plans and injected authority failures.

## 2. Deliver the record journey with synthetic data

- [x] 2.1 PG03, PG04. After 1.3, implement bounded review, paging and single-use publication in postgres.mjs. Verify U for sample-only refusal, incomplete reads, scope changes and replay.
- [x] 2.2 PG05. After 2.1, reuse engine.mjs through postgres.mjs for scoped search and record citations. Verify U compares original bytes, denied sentinels, nonwinning changes and misses.
- [x] 2.3 PG06. After 2.2, bind count to the complete permitted projection in postgres.mjs. Verify U for zero, denied, changed and complete inputs.
- [x] 2.4 PG07. After 2.2 and 2.3, implement staged diff and atomic index replacement in postgres.mjs. Verify U measures reused entries, retired citations and quarantine.
- [x] 2.5 PG08. After 2.4, supervise abort, timeout, rollback acknowledgment and manual retry in connected.mjs and postgres.mjs. Verify U with controlled worker and cleanup failures.
- [x] 2.6 PG09. After 2.5, preempt work and retire the source in connected.mjs and postgres.mjs. Verify U proves stale release denial, expiry and safe unconfirmed status.
- [x] 2.7 PG01–PG10. After 2.6, wire the operator journey into workspace.html, workspace.css and workspace.mjs. Verify U and B with keyboard, pointer, privacy inspection and status recovery.
- [x] 2.8 PG10. After 2.7, exercise tests/postgres-browser.mjs and tests/parity.mjs, update root README and change-local traceability. Verify B, P and G including unchanged independent retrieval and review the synthetic evidence before live work.

## 3. Prove PostgreSQL enforcement under separate authority

- [ ] 3.1 PG01–PG04. After 2.8 and gates L and A in review.md, implement the isolated reader in postgres_worker.py and its parent in postgres.mjs with tests/test_postgres_worker.py and tests/postgres-live.mjs. Verify U, W and L prove profile pinning, current authority, durable admission and real least-privilege view reads. Block if any prerequisite lacks approval.
- [ ] 3.2 PG03–PG09. After 3.1, verify live snapshot consistency, revocation races, cancellation and cleanup in tests/postgres-live.mjs with the approved fixture owner. Run L and W and retain independent database proof.
- [ ] 3.3 PG01–PG10. After 3.2, repeat the real paired walkthrough and regression matrix against the approved source. Run B, P, G, W and L. Reconcile all results, docs, risks and requirement links with independent reviewers. Seal the candidate only after acceptance.
