## Context

The local evaluator has two distinct kinds of authority. A terminal operator chooses a catalog file for one client process. A paired browser indexes roots approved for that session. A principal is a label. The process and its private filesystem boundary enforce access. Neither inventory spans the machine.

| Existing behavior and evidence | Missing decision |
| --- | --- |
| [Catalog CLI](../../../nexus/cli-search.mjs) previews and publishes. [Onboarding](../../../nexus/agents/onboarding.mjs) stores selected paths, principal and optional companion digest. | The operator needs a view of the previous selection and its health. Saved grants omit the include rules. Never infer future authority from a parent path. |
| [Git reads](../../../nexus/agents/git.mjs) resolve a pin or HEAD with network fetching disabled. [Queries](../../../nexus/agents/query.mjs) check original grant bytes on both sides of a read. | A different HEAD neither revokes the pin nor establishes the contents of the working tree. Replacing a file with identical bytes can revive a reader. |
| [Snapshots](../../../nexus/agents/keywords.mjs) reuse eligible records. Opening tolerates a missing index for explicit IDs. [Browser approval](../../../nexus/connected.mjs) verifies selected blobs before serving an indexed pair. | A successful open cannot prove complete index coverage. Distinguish eligibility for repository search from explicit reads. |
| [Source sessions](../../../nexus/agents/sources.mjs) prune on preview, reuse across batches and withdraw by ID. [The worker](../../../nexus/source-worker.mjs) knows digests. [The UI](../../../nexus/workspace.mjs) has progress, review, stop and retry. | Pending rows can hide the active subset. File size misses equal-length edits. The active revision label alone cannot prove completeness. |

## Goals / Non-Goals

Deliver one [operator journey](verification.md) on the existing local application track. Address [card 03](../archive/2026-12-21-rg-eval-evidence-journey/roadmap.md) and [row 2](../archive/2026-12-22-rg-eval-section-index/roadmap.md). Keep [ordinary publication](../../specs/local-cli/spec.md), [indexing](../../specs/nexus-incremental-indexing/spec.md) and [paired access](../../specs/nexus-cw-bridge/spec.md) intact. No host inventory, registry, watcher, database, durable job, new identity model, privileged agent operation or remote transfer. Preserve Phase 0 and Hermes holds.

## Decisions

### Inspect one grant at a time

Use a thin [CLI](../../../nexus/cli.mjs) adapter over shared validation in the existing agents modules. Separate grant shape and current bytes, per-source availability, repository readiness and comparison with HEAD. Derive each result from this invocation. Require trusted private local storage under a single operator. Reject unsafe links, aliasing and ambiguous inputs before disclosure. Reject arbitrary directory arguments and principal overrides. Keep absolute locations, raw errors, document text, credentials and index terms out of the result and logs.

Check shape and limits before I/O to referenced resources. For Git, use the existing bounded commit lookup and selected blob verification. Compare full IDs. Resolve HEAD only as metadata. A pin equal to HEAD means the committed revision matches. Always state that staged, unstaged and untracked content is outside Git results. Never scan working files to assert a clean tree. A separately granted live file is read at check time. Where both live and pinned views of that same file are already authorized, label byte differences from the current commit as possible uncommitted changes. Line-ending conversion can also change bytes. Never claim Git staging status. A folder scan is a point-in-time snapshot. Denied or unverifiable reads cannot appear current.

For lexical index readiness require the companion digest, version, principal, repository, exact ID/path coverage, object IDs, raw text hashes and valid counts/offsets. Compare against the original bounded passage stream on explicit validation. Reuse the reader and verifier. Expose no partial ready result on a corrupt or missing nonwinner. Keep explicit-ID reads under their existing policy. Do not load a model to inspect a grant. Report semantic readiness as unchecked. Revalidate grant identity and bytes before releasing the view. Check results describe a fresh open. A running reader may retain an index loaded earlier.

### Compare before retiring the old path

Compare only a single-checkout, single-pin lexical Git catalog from the existing publisher. Require literal proposal scope even when it resembles the old selection. Reuse the protected Git tree and selection rules. Join by reviewed path and ID, compare Git object IDs, treat renames as removal plus addition and detect collisions. Show removals only while still authorized. Show exclusions separately. Use a read-only selection result before the publisher's nonempty check. Keep unmatched-rule and empty-publication refusals intact. A valid scan with zero eligible entries permits withdrawal alone. An unmatched rule, a failed scan or a timeout cannot prove removal. Never infer that an entire checkout was approved.

Keep separate actions for inspection, preview, withdrawal and fresh publication. A terminal can stop after any action. The existing publisher remains the only writer of new grants. Preserve its no-overwrite and old-grant behavior. Do not introduce a background swap. See [command grammar and recovery](interfaces.md).

| Point of interruption | Observable state and safe next action |
| --- | --- |
| Before withdrawal | No grant change. Inspect again if the plan or active file changed. |
| After moving the active catalog | The original path refuses reads, including misses. Keep it absent. Verify the destination before touching any companion. |
| Companion unavailable or movement fails | State that withdrawal succeeded and reuse is unavailable. Protect remaining files. Use a clean rebuild into an unused path. |
| Fresh build cancelled, blocked or failed | No new usable pair. Keep the old grant withdrawn. Recheck approval, then repeat preview with a fresh output if needed. |
| Process lost after publication | Inspect the exact new pair. If it matches the approved selection and validates, explicitly start new readers. Never overwrite, automatically republish or restore old bytes. |

Use a new, private sibling directory created exclusively under an operator-controlled parent. Move the reviewed regular catalog into it first by same-volume rename. Restrict automated withdrawal to the publisher's validated absolute, single-checkout Git shape. A relative reference could resolve to different data after a move. The retained pair is sensitive and could be used as a grant by anyone with access. Restrict it to the operator for explicit reuse only. The operator must keep the original path vacant for the life of all readers and use a different path for each new grant. This is an operational constraint. The existing publisher does not persist retired names. Prevent cooperating operations from racing via exclusive reservation and identity checks as detailed in the contract. No untrusted concurrent filesystem writers are supported. When this cannot be established refuse the operation. No persistent tombstones or claim of machine-wide revocation. Stop all other readers and address independent copies separately.

### Extend the existing source panel

Use [paired progress](../../../nexus/workspace-openapi.json) with explicit negotiation. Its current schema is closed. A silent extra field would break strict clients. Compute the difference inside the session before pruning, using the existing root, relative path, ID and content digest. Keep only pending classifications and removed counts in memory. Discard on supersession. Derive searchable counts from live membership after pruning. Recheck current session, pending operation and grant on every worker completion, including cancellation, reset, withdrawal and stale success. Use a fresh in-memory operation identity, including when a retry has the same snapshot digest. Check it on both success and failure before writing state or displaying results. A late result cannot install old state. Reuse the existing publication and per-file withdrawal logic. Keep disclosure, chat and citation invalidation together.

### Reuse the workflow for future sources

Carry forward review, explicit scope approval, validation, publication, evidence check and withdrawal. No connector code or shared schema in this change.

| Future source | Approval and evidence boundary |
| --- | --- |
| Folder upload | One named collection of selected bytes, reviewed relative paths and duplicate basenames. Reselect on update. No host path inference or ongoing disk permission. |
| PostgreSQL | Approved read-only view and columns, stable row references and snapshot time. No arbitrary SQL. Storage qualification confers no connector authority. |
| Website | Start with reviewed saved pages, canonical origin, capture time, hash and text offsets. Separately authorize acquisition, destinations, redirect controls and crawl bounds. |

## Risks / Trade-offs

A private directory preserves reusable counts but needs operator retention controls. Show this before withdrawal. A point-in-time check ages immediately. Bind every read to current authority and never label a cached check as current. Already delivered bytes cannot be recalled. Applications must discard stale displays on notification, failure or recheck. Disconnected sessions cannot claim live validation.

## Migration Plan

Review the two [contract additions](interfaces.md) first. Implement the CLI read path and browser observation independently. Gate each mutation on the corresponding denial tests. Roll back by disabling the new invocation and returning the paired client to legacy progress. Discard pending session state. Use existing approved procedures to inspect, rebuild and reconnect at a fresh path. No migration, restored grant, production rollout or release.
