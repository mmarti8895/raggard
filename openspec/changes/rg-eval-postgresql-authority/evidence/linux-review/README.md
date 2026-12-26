# Review a local PostgreSQL source before implementation

Proposed amendments to two active changes at `a04a88bbdff83fa6d4266dcffc75661d30dc4d11`. Nothing here authorizes staging, credentials, connection, setup, security changes or a live session. The [preceding review](../2.1-architecture-review.md) remains unchanged. Its SHA-256 is `afa249b5a6ed11b19ca4280f6a9902425d33f0023a7ad9988b9f7cb14f5bece6`.

## Choose a qualification host

Prefer one independently administered native Ubuntu 24.04 amd64 host **if the custodian can supply it**. The Windows inventory command `wsl.exe --list --verbose` showed Ubuntu-24.04 stopped on WSL 2. No qualifying native host or protected session provider was demonstrated. No distribution was started. Existing WSL tools and package metadata provide [historical evidence](../2.1-amendment/README.md). They cannot establish independent native ownership. If only the developer-controlled distro is available, retain the approved plan and withhold execution. Never provision an alternative implicitly.

| Option | Decision |
|---|---|
| Existing cross-platform Q1 | Preserve the baseline unless owners adopt the replacement. It still lacks the protected Windows and Linux binding. |
| One protected native host | Replace the Windows initiator and relay with one protected local initiator. Keep the guardian, controller and inspection worker. The independent parent verifies guardian exit. No additional service, new runtime dependency or second cluster. |
| Guardian alone or ordinary developer login | Reject. The former loses the independent final witness. The latter cannot exclude operator interference. PostgreSQL cannot enforce custody before it starts. |

Use the existing private supervisor interface. Require independently attested OS login, terminal, boot and session ownership, current operator mapping, protected root and executable closure. Require evidence for inherited hard limits, pidfd identity, private pipes, independent observation and durable reservation through reboot. The [Linux resource limit documentation](https://man7.org/linux/man-pages/man2/getrlimit.2.html) rules out relying on RLIMIT_RSS alone. Preserve 300 s expiry, 120 s staging, 60 s bootstrap including 5 s disposal, 30 CPU seconds, 512 MiB summed resident peaks and every existing byte and freshness limit. Reject any unproved cap. The four-role design reduces coordination. It does not establish that the host or tools can enforce those limits.

## Approve in dependency order

| Work | Approval and outcome |
|---|---|
| [Authority amendment](authority.patch) | Security, database and resource owners review the host substitution. Task 2.1 offline scope consists of the existing supervisor and its test file. Preserve Authority and lab.preflight. Require actual sealed OS integration under separate review. No database during preflight. |
| Authority 2.2, 2.3, 2.4 | Each needs separate development or replay approval and per-run authorization. Verify the private control database, restricted two-tenant fixture, forced RLS, audited admission, driver observations and disposal. Final replay submits expiring evidence to the owners. No automatic A or L. |
| [Source amendment](source.patch) | Require independent A and L, security approval of the live pairing request, cancel semantics, session limits, socket policy and explicit implementation paths. Serialize [unified source manager](../../../rg-eval-unified-source-manager/tasks.md) edits. Rebase and reseal on shared drift before either change proceeds. |
| Source 3.1, 3.2, 3.3 | Qualify the reader and bridge within the harness, then real revocation, cancellation and recovery. Only then run the witnessed paired UI. Each step inherits its verification matrix. Keep the ordinary launcher closed outside an expressly authorized trial. |

The four SQL slots are one each for the reader, controller, independent fixture owner and observer. Use admission before connect. [PostgreSQL role limits](https://www.postgresql.org/docs/16/sql-createrole.html) alone are insufficient. One separately permitted [CancelRequest](https://www.postgresql.org/docs/16/protocol-flow.html#PROTOCOL-FLOW-CANCELING-REQUESTS) may temporarily take the transport peak to five. It cannot execute SQL. Preflight stays at zero. Reject a second exchange, an uncertain close or any proposal to pool across tenants. A global single-connection requirement would prevent this trial.

## Run the proposed operator journey

After explicit trial authorization, launch `./raggard workspace --postgres-profile lab-export` from the protected private terminal. Confirm the scope and pair once. Open **Add Source**, select **Database**, name the source, test the fixed connection, discover authorized views, select fields and preview. Use **+ Add to context** once. Inspect the Orchid citation, cancel a refresh, retry after verified cleanup, then withdraw and verify stale handles fail. Ordinary Nexus remains disconnected. The evaluation supports one preapproved read-only projection in one paired workspace. No credential form or arbitrary database configuration is proposed.

The existing [pairing check](../../../../../nexus/connected.mjs) accepts one code field. The live variant needs one additional request member, `postgresLaunch`, to reject stale documents after port reuse. It carries no authority. Preserve synthetic and legacy schemas. Live cancellation must invalidate an unpublished completed review as well as in-flight work. See the proposed interfaces and PG01–PG10 scenarios in the source patch. Approval of these behavior and API changes is separate from offline supervisor development.

## Resolve dependency holds separately

| Evidence | Required disposition before use |
|---|---|
| [Ubuntu OpenSSL](https://ubuntu.com/security/CVE-2026-120666) | Noble lists work in progress. The recorded libssl3t64 3.0.13-0ubuntu3.18 lacks accepted remediation. Require signed fixed bytes and isolated linkage, TLS and regression replay. A proposed build or socket-only profile cannot clear this hold. |
| [Ubuntu libxml2](https://ubuntu.com/security/CVE-2026-137073) | Noble lists deferred remediation. For the recorded 2.9.14+dfsg-1.3ubuntu3.10 require an independently accepted non-applicability determination or signed fixed bytes. Repeat for the actual host closure and for live execution. |
| [Selected dependencies](../../dependencies.md) | Preserve PGDG 16.16-1.pgdg24.04+1, libpq 16.16 and psycopg 3.3.9 as candidates only. Check signed packages, hashes, mapped libraries, lock, SBOM, notices, license, security and loader identity for the new host. Review any changed pin separately. No driver or pool substitution. |

A public advisory lookup cannot attest local files. Keep [Phase 0](../../../../../docs/phase0/PRODUCTION_READINESS.md) and [remediation](../../../../../docs/phase0/SECURITY_REMEDIATION.md) gates in force. The security and database owners must explicitly accept the private socket and TLS applicability. If TLS is mandatory, stop. No TCP fallback.

## Verify the review

Use [the planning checklist](todo.md) and [the implementation prompt](next.md). Both patches are relative to their individual change roots. For review use a fresh disposable copy of openspec outside any repository. Use absolute patch paths. Run `git -c core.autocrlf=false apply --whitespace=error --check` then the same command without `--check` in each copied change directory. Apply authority before source. Validate from the copied project root. Reverse in the opposite order with `--reverse --check` then `--reverse` only in the disposable copy. Require exact original file bytes, including the four and eleven completed marks. Keep each original review.sha256 intact.

For [authority](authority.sha256) and [source](source.sha256), compare the exact ten paths. Exclude review.sha256 and evidence only. Reject extra, missing, repeated, linked or unsafe paths. Sort relative slash paths by UTF-8 bytes. Hash each path, NUL, ASCII decimal byte count, NUL and exact bytes in one SHA-256 stream. For the normalized planning seals only, restore the four and eleven completed task marks to unchecked in memory. Require the raw aggregates below as well. Never normalize a patch, raw file or historical manifest.

| ID | Baseline planning SHA-256 | Proposed planning SHA-256 | Proposed raw aggregate including current marks |
|---|---|---|---|
| authority | `865bf5fc6509a3d06b3515507cb8fdbea50054bafd11ee457fbb30d496df1a69` | `c0a620a48fcc9746e6d62073c8621fb9099c2f145bb01f812812fe142e832632` | `142f9c6ddf713a1e8fa564f8b76ec2ea2652b6228f4aca41605ac92bbbc0ce54` |
| source | `098920a0ea564d1b31ff4c6ef32bb13930ae67613f76403ff80d71aa88074719` | `398c27e11ab65cc6f437d0219eaefed60285511174408529efdf747c1dc7172d` | `6a8a9f19f556e542defbbeda9c50f123d875689948bd476a7e4cce4406c1395d` |

The two raw patch SHA-256 values are `9eccb10bcc7b489e71f4022369f8e6e4509fcb75db56681f67ae85ebd40e55ba` for authority and `838e8923b6cd51bffffb27d319d6b8868fc81c437d6be1d47069119f2b53e292` for source. Verify [the review set](inputs.sha256) by the same path and byte algorithm without normalization, over this directory excluding inputs.sha256 itself.

OpenSpec 2.4.1 with telemetry off accepted both baselines and both proposed changes. The combined tree passed 32 of 32 strict validations. Commands were `openspec validate <id> --strict --no-interactive` for both IDs and `openspec validate --all --strict --no-interactive`. Both patches reversed byte for byte. No live provider, operating limits, security remediation, product code, test run or browser result is certified by planning checks.
