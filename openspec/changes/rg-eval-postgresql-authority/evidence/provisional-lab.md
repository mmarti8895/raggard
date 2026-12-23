# Provisional lab manifest for owner review

**Offline only. Every execution permission is withheld.** This record describes decisions. It has no loader and conveys no entitlement. A staged profile, matching hashes or successful unit tests cannot grant access. No cluster, connection, active profile, operator approval nonce or real credential exists from this work.

| Decision | Status | Required independent evidence |
|---|---|---|
| Q-dev | BLOCKED | Security, database and resource owners review this design and the issuer, protected runner, input ownership, bootstrap caps, storage and disposal assumptions below. Then authorize development of 2.1 only. |
| Q-run | BLOCKED | Operator and owners approve exact sealed executable inputs, mode, host, identity, lifetime, offline restoration, inspection and cleanup per run. Preflight is read-only after approved staging. No cluster in 2.1. |
| A | BLOCKED | Security and resource owners accept measured expiry and limits, profile origin, mapping and independent rights, recipients, actual revision changes, atomic audit, grammar, driver inventory and qualified runner. |
| L | BLOCKED | Database owner and operator accept exact assets, isolation, roles, observer, cancellation, retention, removal and private socket. Security and database owners must explicitly accept TLS inapplicability on this socket. Otherwise stop. |
| Source | BLOCKED | Separate reviewed source amendment and integration approval per [handoff](../review.md), current A and L and a fresh source run permit. No Q approval transfers. |

## Unresolved inputs

- Issuer, protected out-of-band manifest pin, operator identity proof, principal and tenant mapping, inherited channel, run identifier and nonce, policy and credential revisions, expiry and maximum ACL age are unset. The security and resource owners must designate them. A shared OS account cannot choose an identity. Require an immutable input snapshot and trusted absolute interpreter. Reject unsafe effective rights, writable ancestors, extra entries, replacement, expired proof or unverifiable same-user isolation.
- The database owner has not selected a protected temporary root, verified process identity, bootstrap and disposal owners, observer, socket identity or executable seal. The proposed separate control database in one disposable cluster remains unapproved. No authentication material or actual roles are specified here.
- The operator and owners must bound bootstrap duration, per-phase elapsed time, CPU, RSS, disk and pipe I/O, metadata, queue, workers, independent control and observer connections, interruption, cleanup and retained audit volume and lifetime. No numeric lab envelope has been approved. No measured live limits exist. Stop before staging on any missing prerequisite.
- Use the narrower of approved limits and [source ceilings](../../rg-eval-postgresql-source/verification.md#bound-the-experiments). Preserve one active operation and one source worker and connection, 900 s session, 10 s request, 5 or 9 s operation with final second reserved, and 5/2/5 s statement, lock and idle maxima reduced to remaining time. Q must exercise independent watchdog, lock and transaction observation, orphan quarantine and removal of exact owned resources.

## Candidate inventory, never an installation list

Use [dependency selections, hashes, licenses and open dispositions](../dependencies.md) and the [prerequisite investigation](../../rg-eval-postgresql-source/evidence/prerequisites/live-gates.md). No new dependencies. Historical reports remain inputs for revalidation.

- WSL 2 Ubuntu 24.04 x86-64, system CPython 3.12.3 (3.12.3-1ubuntu0.19), dpkg 1.22.6ubuntu6.7. Require isolated startup, known paths and verified import set. Recheck WSL-29 and Portability-45, all 26 rendered inputs, 12 replacements, 49 observations and 18 archives. Never automatically replay the reproduction recipe.
- Private PGDG server, client and libpq5 16.16-1.pgdg24.04+1. Verify signed metadata, 1,945 members, sole approved alias and effective native library identities. Require psycopg 3.3.9 pure Python with that libpq, typing-extensions 4.16.0 and retained pool 3.3.3 for bundle identity only. No pooling, alternate driver, JIT or extensions. Confirm notices, lock, SBOM and current advisory dispositions including the OpenSSL and libxml2 findings in the selection record. No waiver. No native library loaded or verified here.
- No qualified Linux launcher in this candidate. Defer Node and Git provisioning and network permissions. The Windows offline Node version carries no live clearance. Require fresh tool and license review for subsequent launcher checks.
- Later approvals must separately cover fixture and observation development, sealed executions, synthetic logins and rotation, exclusive socket with server peer verification and SCRAM, forced tenant isolation, reviewed view and grants, control-only transactions, exact driver and server agreement, independent interruption and disposal. No TCP fallback. Preserve the launcher refusal and existing read-only retrieval surfaces.

## Operator boundary

The normal launcher must return the generic profile-unavailable message before pairing. It grants no new agent capability. A later approved UI must distinguish synthetic disconnected mode from verified connectivity and independently show the verification time. No live mode, accessibility result, performance qualification or production readiness follows from this record.
