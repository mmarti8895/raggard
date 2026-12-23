# Design

## Context

[Roadmap row 3](../archive/2026-12-22-rg-eval-section-index/roadmap.md) calls for one human-managed source containing addressable children. [The lifecycle change](../rg-eval-catalog-lifecycle/evidence/results.md) supplies a proven review and withdrawal sequence. Its disk grant and paired cookie have no authority in a static tab. [Current proof and gates](review.md) record the distinction.

| Existing responsibility | Reuse | Missing behavior |
| --- | --- | --- |
| [Local app](../../../nexus/app.mjs) | `addSource`, modal, source panel, composer, command palette, `selectSources`, `invalidate`, privacy and recent runs | One file at a time. A basename and one text field lose hierarchy. Flat counts and index-based actions need a group view. |
| [Privacy](../../../nexus/policy.mjs) and [connected folder](../../../nexus/agents/folder.mjs) | Name checks, strict decoding, deny before processing, reject content needing masking for exact bytes | Native enumeration, link checks and Git's ignore matcher need OS authority. Browser data cannot establish those facts. |
| [Engine](../../../nexus/engine.mjs) and [Explore](../../../nexus/explore.mjs) | `selectionSize`, `passageRows`, `keywordCounts`, `run` with lookup, exact search, evidence and run details | A graph source node can take a prefix. Existing citations show a name and excerpt. Browser passage starts are UTF-16 indices. |
| [Connected workspace](../../../nexus/connected.mjs), [source state](../../../nexus/agents/sources.mjs) and [operator CLI](../../../nexus/cli-sources.mjs) | Preserve existing workflows and test the same lifecycle outcomes. Use paired review, active count and supersession semantics as precedent. | They accept trusted roots or granted catalogs. A picker delivers bytes. No conversion between these authorities. |
| [Registration](../../../docs/contracts/connectors.md), [v1 contracts](../../../docs/contracts/v1.openapi.json) and [transport parsing](../../../src/raggard/v1/interfaces.py) | Respect single resource identity, review and operation boundaries. | The production registry, resource_add, discovery, ACLs and durable checkpoints are outside this tab. No second registry. |

## Goals / Non-Goals

Deliver one named source per approved folder selection with complete search over the admitted files. Keep ordinary files and paste compatible. Do not concatenate child text, infer folder identity from its label, crawl a host, upload bytes, retain file handles, persist content, or change paired and agent contracts. Full filesystem and 150-file acceptance remain on the authorized connected path. This bounded tab extension does not discharge production or full CW-01 acceptance.

## Decisions

### Keep the data where the operator selected it

Extend the current static workspace. One proposed browser-only helper, `nexus/collection.mjs`, owns path validation, bounded inspection, review and matching of reusable rows. Add only that static asset to the [GET allowlist](../../../nexus/server.mjs). Preserve exact Host checks, no-store, the CSP including `connect-src 'none'` and no form submission. No worker, new API, dependency or second ranking implementation. Native folder APIs and the Node scanner would require broader permission or a transfer. A single concatenated document would evade file caps and break citation identity.

Use a native directory file input with `webkitdirectory` under an explicit user action. Feature-detect support and require nonempty `webkitRelativePath` on delivered files. Validate the complete list before any content read. No drag traversal, browser-specific persistent handle or guessed hierarchy. The operator must select a curated export free of links, submodules and inherited ignore rules. Explain this before choosing. Require explicit acknowledgment before reading. Refuse visible repository or ignore markers anywhere, even under otherwise excluded directories. Native chooser omissions and empty directories are unknowable. Never claim complete disk coverage. Route policy-sensitive trees to the connected workflow for a separate root review.

### Preserve identity and capacity

Use the existing in-memory document list as the only searchable text store. Represent each child as a normal engine document plus private collection membership, exact safe relative path, byte size and digest. Use a fresh tab-local identity per add, a shared display name, revision and one enabled state per group. Derive the group view from membership. If the group is unavailable retain at most its safe retry label, identity and disabled preference, subject to the same source-count bound. Multiple named collections can coexist under the same tab bounds. Identical content in different collections confers no shared access or reuse. No duplicate mutable source list. Keep display labels separate from authorization keys. For example, reserve a unique engine name from the pair of validated group name and child path separated by a slash. The group name cannot itself contain a slash. Keep the exact path separately. Use an unambiguous child lookup keyed by collection identity and exact path. Enforce unique engine names against ordinary documents in both directions. Resolve evidence by captured identity, revision and row start. Never parse a label to authorize access.

The scan and indexing bounds below are proposals for this one new path. Keep lower existing limits. Count each child, including disabled files and the bundled guides, against storage. Check capacity using the full resulting tab after subtracting only the replaced group. Refuse complete operations over budget. No sampling or automatic deselection.

| Boundary | Limit and enforcement |
| --- | --- |
| Browser-delivered list | At most 2,048 file entries and 8 MiB of total declared file bytes, including skipped files. Use safe integers. Bound all relative-path metadata to 128 KiB UTF-8 in total and 1,024 bytes per delivered path. These last two are proposed safety ceilings for this picker. |
| Candidate | At most 400,000 bytes per eligible text file. One read at a time. Check actual length and fatal UTF-8 decoding with BOM preserved. Reject read or size drift. Release raw buffers promptly. |
| Tab | At most 20 stored documents and 100,000 UTF-16 units across existing and proposed text. Each proposed group must fit 1,000 passages on its own even if disabled. Independently allow at most 1,000 enabled passages, 500 question units and existing graph limits. Account for a pending draft before retaining the next text. Reserve a slot for any unavailable group without children. |
| Work | One active review operation. Separate monotonic deadlines of 8 s to inspect and 9 s to index, excluding chooser and human review time. Bound each wait by remaining time, yield between files, check cancellation within passage batches and before disclosure. A 10 s outer UI timeout cannot extend either deadline. No automatic retry. |

### Preview, publish and reuse

Follow [the operator contract](interfaces.md). Validate safe metadata first. For each admitted file apply the existing name and privacy rules at least as strictly as connected folder defaults. Skip any content needing redaction. Ordinary paste and file masking remain unchanged. Count passages for admission without building the keyword index. Use browser SHA-256 over the original verified bytes. Compute the snapshot digest over a version-tagged deterministic UTF-8 JSON array of sorted path, byte length and child digest tuples. Include only eligible children. Report the selection time separately. No SHA-256 support means no publication. A digest proves content equality only.

After confirmation, build keyword counts by passage start. Reuse only when identity, relative path, original digest, policy generation and index semantics all match. Re-read every newly delivered candidate during preview. Index only the reviewed in-memory text. Verify against fresh counts in tests. `run` still splits and ranks current passages. Its optional lookup supplies reviewed counts for the correct child and start. Ordinary documents use existing behavior. No claims of persistent indexing or avoided file reads.

| Event | Searchability and cleanup |
| --- | --- |
| Add or open refresh picker | Announce what confirmation allows and when old access ends. No mutation on chooser dismissal. |
| Nonempty replacement list delivered | Immediately suspend the entire previous group, clear dependent views and drop its text. Keep only a private comparison and reuse map of permitted old paths, digests and bounded counts for this single operation. Never serve results from it. This conservative choice simplifies authority during partial reads. |
| Review | Discard removed and changed counts as identified. Report removals by count alone. Do not offer confirmation until every row and boundary is verified. No automatic approval even if the revision repeats. |
| Confirm | Bind operation identity, name, collection, ordered set, snapshot, current scope, policy and capacity. Recheck all before one synchronous publication. Preserve the prior enabled preference on refresh. No partial queryable prefix. |
| Cancel, fail, time out or close after handoff | Invalidate the operation before releasing state. Drop draft, retained comparison, handles and pending counts. A failed add leaves no group. An interrupted refresh leaves an unavailable group with **Select folder again** or **Remove**. A retry starts clean with no implicit reuse. |
| Remove or change privacy | Revoke before cleanup. Remove the group and cached work, including any pending replacement. For a policy change, withdraw affected collections conservatively and require new selection. Keep existing ordinary document projection. Never restore on relaxation. |
| Late completion | Accept a result only for the current operation and still-authorized scope. An earlier callback cannot publish, repaint, refocus or remove a later operation. Clear the input value to permit same-folder retry. |

Handle stale asynchronous results at the boundary with a single operation identity and cancellation signal. Use one abortable FileReader for folder reads, clear timers and release the reader on settlement. Abort on invalidation and wait for read termination before scheduling another read, including across attempts. Serialize any already-started, non-abortable digest before starting another. Ignore its late settlement and release references. Invalidate old views on replacement, publication, withdrawal and policy changes using the existing invalidation path. Include modal content, hidden panels, answer, question draft, recent runs, palette, Knowledge, Executions, Studio diagnostics and any retained citations. Do not delete unrelated documents. Close or reset drafts when navigation supersedes them. Reload clears all content. Clear on page exit and prevent back-forward restoration of a withdrawn view.

### Keep search and citations exact

Apply **Search only this folder** before passage selection and ranking. Keep the current scope visible and use the same authorized documents for composer counts, budget, Studio and diagnostics. Validate that the configured graph source limit can include the entire requested selection whenever a collection participates. Refuse partial input with corrective guidance. Leave result-count limits intact. Recheck membership and policy on each display, including historical runs. Deselecting is a reversible search preference, never a withdrawal. Do not fall back to another source on a stale target.

Use `passageRows` start and exact excerpt length to map the selected occurrence. Count LF before start for a one-based line. UTF-8 encode the original text prefix and the excerpt separately to obtain start and exclusive end. Preserve BOM, whitespace, CRLF and non-BMP characters. Verify the exact slice before showing it. Use the original byte digest of the child. No global search for the first occurrence. Resolve all displayed labels through safe text rendering.

## Risks / Trade-offs

A curated snapshot cannot report later disk edits. Label it as a snapshot and require fresh selection. A browser that omits links or ignore files cannot attest host policy. Block unreviewed trees. A full refresh temporarily removes all group searchability. Explain this before the picker. A tab may run out of space despite one visible group. Show real remaining child capacity. No invisible bypass for large trees.

Carry forward the user sequence of scoped preview, approval, evidence, refresh and withdrawal for future PostgreSQL views and website captures. Their identities, authority and citations require their own contracts. Never generalize file paths into SQL selectors or URL permissions here.

## Migration Plan

Ship only after approved local implementation and the [verification matrix](verification.md). Exercise File and Paste first, then Folder. Unsupported browsers keep the existing entry points. No migration or data backfill. Roll back the scoped UI, helper and allowlist entry together, close affected tabs and restart the static server. Recheck existing import and connected flows. Old snapshots are intentionally ephemeral. No grant restoration or rollback of the lifecycle change.
