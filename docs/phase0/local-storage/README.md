# Test the disposable evidence database

[RG-DEV-LOCAL, task 1.3](../../../openspec/changes/archive/2026-12-20-rg-p0-local/tasks.md) under [ADR 0014](../../adr/0014-phase-zero-tracks.md). This contributes evidence to CORE-017, CORE-019, HUB-018 and FR-04. It tests a derived projection of synthetic evidence. The [integrated journey](../../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md) runs the browser and agent interfaces against this private profile. Ordinary workspaces and agent catalogs remain independent of it.

## Operator procedure

Use PowerShell 7 from the checkout on the reviewed Ubuntu 24.04 WSL host. First check the [staged lab prerequisites](../../../evaluation/dependencies/postgres_controls/WSL.md), [reviewed host and replacement archives](../execution/postgres-portability-45/REPRODUCE.md) and [test launcher](../../../database/tests/verify.ps1). The launcher needs the private lab at `/home/raggard/pg29`, its input archive and the 18 original archives in `%LOCALAPPDATA%\Raggard\qualification\native-33\rg-archive33`. If a pin fails, stop and review the input. Keep the original pins.

```powershell
pwsh -NoProfile -File database/tests/verify.ps1
```

One invocation performs startup, migration, synthetic writes and reads, backup, rollback, restart, restore and shutdown. Run it again for a clean reset. It accepts no database URL or user files. Expect the three preflights to pass, an exit code of zero, seven check groups and two reaped servers. Compare the SQL and extension hashes in the last line with [the receipt](receipt.json). Device and inode numbers can change.

- Startup restores pinned PostgreSQL 16.16 and pgvector 0.8.7 into private memory-backed storage. Only the disposable test uses local trust and synthetic login roles. Its Unix socket has mode 0700 in a private mount and network namespace. No TCP listener is enabled. These tests verify SQL authorization, not authentication.
- The test installs [v1](../../../database/001_projection.sql), then [v2](../../../database/002_rank.sql). Both support repeated application to this lab. [Rollback](../../../database/002_rollback.sql) removes the v2 ranking function while preserving v1 rows and grants. Reapplying v2 restores the operation.
- Backup streams the synthetic projection through binary COPY into test memory. Recovery creates a second, empty database, installs both migrations and restores evidence with zero grants. Readers see nothing until the operator reconciles current policy from the restarted source database. A revocation newer than the backup continues to deny access. If current policy is unavailable, keep the restored projection closed.
- Shutdown checks the exact owned process, requests a bounded fast stop, reaps the server and checks process, PID file and socket cleanup. The namespace expires on exit. No persistent backup, package installation, production credentials or existing database are involved.

## Storage contract

A trusted publisher supplies complete, immutable revisions with scoped source IDs, locators, reviewed excerpts and 256-dimensional vectors. The projection is replaceable. [Refresh](../../../database/refresh.sql) runs inside the transaction staging a new revision and advances the grant only from the expected epoch. A failed update requires rollback and a current policy check. [Revocation](../../../database/revoke.sql) advances the epoch and denies access without relying on physical cleanup. A zero-row result requires reconciliation before assuming success.

Readers are non-owner members of `rg_reader`. The session login must match the grant. Tenant and node settings narrow visibility within each read-committed transaction. A grant carries finite freshness of at most one hour. Expired or absent grants and older snapshots return no rows. Forced row security filters candidates before cosine ranking. The bounded function returns up to 64 matches with locator, revision, excerpt and SHA-256 of the UTF-8 excerpt. Service integrations must also recheck before disclosure and prevent raw SQL access.

## Verification on 20 December 2026

Base `c65cba4`. The first live test failed with `AssertionError: projection unavailable`. A generated digest failed PostgreSQL's immutability check, so v2 now computes it when reading. A recovery attempt exhausted the non-reserved connection slots. The test closes its first readers before restore and keeps the eight-connection cap. Independent review requested explicit extension identity checks. A misplaced extension initially produced an undefined type error. V1 now checks version and schema before creating projection objects and rejects the wrong schema with SQLSTATE 55000. Only the reviewed 0.8.7 binary ran.

The final [SQL unit and recovery run](../../../database/tests/projection.py) passed against both real databases. All 26 top-level implementation statements executed. The driver counted 18 in v1 and 5 in v2. The three single-statement files ran with rollback, refresh and revoke assertions. The suite also exercised both outcomes of the extension guard, rank limits, a closer hidden vector, principal and scope checks, grant expiry, failed and successful publication, stale retries, withdrawal between two reads, restart and recovery. The verified extension binary hash starts with `2662baf4d36e`. Original lab and host inputs matched before and after the run.

```powershell
uvx --offline ruff check database/tests
uvx --offline ruff format --check database/tests
uvx --offline --python 3.13 mypy==1.18.2 --platform linux --python-version 3.12 --cache-dir "$env:TEMP/rg-dev-storage-mypy" --explicit-package-bases --check-untyped-defs database/tests/projection.py
```

Limits include synthetic vectors and policy, privileged migration and fixture writes, no end-user access, no durable service and no timed disaster recovery drill. Full database, dependency, authentication, audit and release acceptance remain separate.

## Compare pgvector and the local workspace

This is one integration check for task 1.4. It requires the same lab, Node 24, the locked Nexus packages and the locally staged [Potion model](../../../nexus/agents/potion.mjs). The [comparison](../../../database/tests/corpus.mjs) verifies the [synthetic manifest](../../../eval/manifests/development.json) and uses only those source bytes. The encoder validates its local assets. No model or package download is part of the test.

```powershell
pwsh -NoProfile -File database/tests/verify.ps1 -CompareVectors
```

The Node process builds the workspace indexes and runs vector search. The bounded test passes actual 256-dimensional passage and query embeddings to an isolated PostgreSQL cluster. The synthetic login `tester` has read access to only the active grants for tenant `dev` and node `notes`. This is the same lab-only socket trust boundary as above. The operator changes grants between cases while retaining the stored evidence. Each read checks the complete visible source set before comparing ranked results with local citations and expected labels.

On 20 December 2026, base `bcce8c5`, the initial identifier query returned three rows in PostgreSQL and one in Nexus. The [matching query](../../../database/matches.sql) now uses the same three-result cap and 0.5 cosine floor. All 12 [case results](vector-parity.json) agreed, with nine byte-checked excerpts. The question “Orchid basalt queue drains” returned guide line 2 then runbook line 2. The query `ZINC482` returned private line 2 while permitted and nothing after revocation or withdrawal. The Unicode source verified bytes 13 through 56 inclusive. All results matched source hash, locator, excerpt hash and order. Each receipt revision is a decimal string to preserve integer precision.

The fixture uses one section per file, one passage per line, a numeric revision derived from the first 15 hexadecimal digits of each source hash and the full hash in its locator. These revision numbers are test labels only. Production versioning needs authoritative ordered revisions. SQL breaks ties by source and locator and keeps repeated excerpts. Nexus preserves source order on ties and deduplicates text. This corpus does not establish equivalence for ties, duplicates, threshold rounding or arbitrary documents. No live browser, API, model answer or release acceptance is implied by the comparison.

The original recovery path passed all seven groups again with the updated test harness. All three server starts across both commands stopped and reaped. The original [receipt](receipt.json) retains the prior harness identity. The [comparison receipt](vector-parity.json) records the shared updated child digest. Both commands together exercised all 27 top-level SQL statements, including the added match query. Ruff, Linux-targeted mypy and Prettier checks passed. Node 24.14.0 reported 100% lines, branches and functions for the new corpus test driver with this command. It emits synthetic vectors, so only the summary is displayed.

```powershell
node --test --experimental-test-coverage --test-coverage-include='database/tests/corpus.mjs' --test-coverage-lines=100 --test-coverage-functions=100 --test-coverage-branches=100 database/tests/corpus.mjs | Select-Object -Last 11
```
