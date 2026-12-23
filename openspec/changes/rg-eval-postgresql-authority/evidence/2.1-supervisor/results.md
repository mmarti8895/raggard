# Task 2.1 supervisor checkpoint

**Partial. No Q execution.** The first unverified criterion is authenticated runner and operator binding with independently protected inputs. The lab account can modify the current inputs. [Readiness and proposed limits](readiness.md) records the decision, unresolved permissions and exact inventory. No PostgreSQL startup, runtime restoration, network request, credentials, host change or later task. The approved task list remains at 4/8.

## Recovery and traceability

Started from f28be323a61b50005e941f2bcc07c5a419c79f6a with existing uncommitted work. Verified the ten-file aggregate efe63f0a96be17047788f965912ec37f7f6018261c3b30ab2ffecb1f50ee1a78 and all 327 checkpoint inputs before edits. Verified the original ten-file source plan, 299 authority inputs, 281 source entries, prerequisite report and 219-entry disposable recovery. No approved planning or source artifact changed.

| Requirement | Offline proof | Outstanding Q proof |
|---|---|---|
| PA01 | Inherited authority checks, nonblocking per-root guard and nonce replay refusal across synthetic adapter reconstruction. Previously verified launch and budget guards retained. | Trusted issuer, external pin, process identity, authenticated operator and protected storage. |
| PA04 | File or symlink ancestors of another entry now fail even at the expected cardinality with a recomputed pin. Read-only artifact and metadata checks passed. | End-to-end supervised staging, immutable bytes and actual loader evidence. Database peer verification requires a later approved task. |
| PA07 | Fresh in-process challenge created after disposal, bounded observation age, exact owner, launch and root binding, actual synthetic occupancy and no release while acknowledgment remains uncertain. | Independent physical inspection, resource metering and durable exclusion across owner restarts. |

The synthetic gate is supplied by a trusted owner and shared across all of its adapters for one root. A competing adapter cannot enter while a release acknowledgment is pending. Loss of the owner requires independent recovery. An object identity used in these local tests is not a transport authenticator.

## Behavioral and independent verification

- Red on the previous harness. Five failures reproduced. A precomputed zero, a competing attempt during lost acknowledgment, a new adapter after interrupted release and two ancestor collisions all produced CHECKED. The expected outcomes were refusal or unconfirmed cleanup.
- Security and regression review identified a second defect. The default synthetic observer re-stamped an old zero even with occupied scratch. A no-op disposal returned CHECKED instead of CLEANUP_UNCONFIRMED. Recomputed occupancy, retained malformed proof tests and confirmed that a fresh nonce remained blocked. Corrected the clock double so observation time follows its injected clock. Refreshed the delayed decision so age cannot mask the dispatch cutoff. Final independent regression review found no outstanding defect on the synthetic surface.
- The lead performed the read-only WSL checks and all test commands. Reviewers inspected code and did not run live checks or grant permission.

Run the [O and V commands](../../verification.md) from the repository root with task 2.1, existing tools, isolated temporary coverage and analysis caches, offline npm and telemetry disabled. Verify both imported file paths, then inspect the coverage JSON named executable functions. Repeat the [three missing-channel invocations](../2.1/results.md#reproduce-offline-verification) with no staged runtime or runner.

| Check | Observed result |
|---|---|
| Python discovery and coverage replay | 82 passed in 2.392 s and 82 passed in 6.880 s. Includes 39 preflight tests. |
| Private authority | 371/371 statements, 54/54 branches, 31/31 named executable functions |
| Lab harness | 234/234 statements, 20/20 branches, 13/13 named executable functions |
| Ruff check, Ruff format check and mypy | All four files passed. Python batch 12.687 s with caches removed. |
| Direct isolated command controls | Three expected exit codes of 4. Empty output and no application imports. |
| Node launcher and engine, policy, workspace | 1 and 66 passed. No skips. |
| Historical PostgreSQL controls and cache exclusion | 6 and 6 passed |
| Strict change and tree, Git whitespace and status | Valid, 32/32, no whitespace errors. Retained pre-existing Git line-ending warnings. |

The passing O and V commands exited zero. Direct refusal controls are separate from the 161 tests. No actual Q receipt exists. No operational postmaster or supervisor cleanup claim.

## Reproduce the artifact comparison

Use the reviewed lab account only, a clean environment and system Python with isolated startup. Read the approved [WSL profile](../../../../../evaluation/dependencies/postgres_controls/WSL.md) and [portability procedure](../../../../../docs/phase0/execution/postgres-portability-45/REPRODUCE.md). Limit the check to manifest comparisons, effective access and read-only file observations. Recompute WSL input and output hashes using the declared LF projections and ordered replacements. Apply only the twelve recorded overlay substitutions in memory. Compare host files with observed_host and archives with security_replacements. Verify the outer archive before streaming the three native archives and three wheels by size and hash. Compare the native non-directory set with installed-files.json plus the reviewed alias. Use readlink for links. For signed metadata read exact Git blobs with git cat-file blob at the recorded HEAD and verify the retained binary keyring and InRelease with offline gpgv. Compare the signed package indexes and exact archive records. Do not run staging or any namespace, database or network step.

## Recover this revision

Verify this directory's inputs.sha256 using the [raw hash convention](../offline.md#recovery). It includes the previous manifest's paths at current bytes, that manifest, supplemental reference files and this evidence except the new manifest. Recover the earlier 327 entries with the following disposable procedure.

1. Verify [supervisor.patch](supervisor.patch) at 99b02354ce7bfb412d77ec9fba35174db89f8f2a1ab2d31f0378e15cc1edcc07. Copy only the two current lab Python files into an empty temporary root preserving the nexus/tests hierarchy.
2. In the temporary root run git -c core.autocrlf=false apply --reverse --check with the absolute patch location. Repeat without --check. Never apply it to the checkout.
3. Use those two restored bytes for the earlier [manifest](../2.1/inputs.sha256) and live bytes for its remaining 325 entries. Require the exact raw manifest hash a883f3107ec56230d89ee2a6c2829e22847eb49cd3634d123f7989e1714c90df. Remove the disposable copy. Follow the [earlier recovery](../2.1/results.md#recovery-and-scope) for prior seals. Exclude this new sibling from earlier closed-set enumeration only. This procedure passed on the final files.

## Next implementation boundary

Keep Task 2.1 unchecked until a separate, exact reviewed supervisor binding and per-run approval produce genuine preflight and independent disposal evidence. If no owner-supplied runner exists, review its design and paths before implementation. No authorization transfers to Task 2.2.

Conditional Task 2.2 prompt for use only after a verified 2.1 handoff and fresh fixture development approval

~~~text
$poteto-mode
$openspec-apply-change rg-eval-postgresql-authority
Read C:/Users/mmart/Documents/Raggard-OpenSpec-Poteto.md.
Execute E then D for Task 2.2 development only under all contracts.
Verify planning SHA-256 efe63f0a96be17047788f965912ec37f7f6018261c3b30ab2ffecb1f50ee1a78,
the separately confirmed final Task 2.1 candidate, actual Q preflight receipt,
owner decisions, uninterrupted chain of evidence and independent disposal.
Stop if any is missing or stale. Require separate security, database and
resource-owner fixture development approval for the exact Task 2.2 scope.
Implement only the reviewed private fixture, control and audit paths with
synthetic tests first. Preserve all security gates and 100% coverage.
Run O and V and obtain independent database and security reviews.
Seal proposed fixture inputs and request separate per-run Q fixture approval.
No live execution, installations, downloads, host changes, credentials,
network access, cluster start, later tasks, publication or Git history changes.
Keep 2.2 unchecked until all required qualification evidence passes.
~~~
