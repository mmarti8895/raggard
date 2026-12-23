# Design

## Context

Use local evaluation under [ADR 0013](../../../docs/adr/0013-local-workspace-evaluation.md), [the section roadmap](../archive/2026-12-22-rg-eval-section-index/roadmap.md), the two PRDs, existing resource authorization and [readiness holds](../../../docs/phase0/PRODUCTION_READINESS.md). The [history and review record](review.md) separates archived demonstrations from current gaps. Paths below are relative to `nexus/`.

| Existing surface | Reuse | Gap to address |
|---|---|---|
| `index.html`, `app.mjs`, `app.css` | Sources, composer, shared dialog, themes, local search and graph | `addSource` combines text with `files[0]`, slices a filename to 120 and appends one document. `folderDialog` replaces the form. Global action routing closes dialogs. |
| `collection.mjs`, `engine.mjs`, `policy.mjs` | Tree and byte checks, diff, incremental build, citations, inspection, storage and passage accounting | A multi-file review needs one proposed selection, conflict handling and a single publication. |
| `server.mjs`, `connected.mjs` | Distinct static allowlists, standalone offline CSP and separately paired loopback session | Shared presentation requires explicit asset mapping in each participating entry point. No route bridge. |
| `workspace.html`, `workspace.mjs`, `workspace.css`, `agents/sources.mjs`, `agents/git.mjs` | Server-selected grants, preview, progress, revision checks, citations | Pairing reports source capability before root kinds are known. All-root preview can prune files and invalidate evidence. Search cannot accept a client-selected subset. |
| `cli-workspace.mjs`, `postgres.mjs` | Exclusive injected synthetic session, separate test, metadata, sample, approval and withdrawal actions | No ordinary live reader. A review token can outlive a completed request. Cancelling a running request cannot be assumed to revoke a completed review. |
| `tests/dom.test.mjs`, `tests/browser.mjs`, `tests/collection-browser.mjs` | Actual keyboard, masking, fidelity, refusal and recovery cases | Some locators expect an enabled invalid Save or the old form. Change the observable path while retaining every outcome. |

## Goals / Non-Goals

Make common inputs work in a single visit with no configuration editing. Let users verify exactly which sources will participate in the next query. Preserve the existing modular application, provider independence, evidence rules, operator control and independent browser and agent grants. No change to graph execution, authentication, SQL authority, transports, persistence, production readiness or connector scope.

## Decisions

| Decision | Benefit | Alternative and cost |
|---|---|---|
| One small private browser module `source-manager.mjs` for choice, state and common controls, with existing entry points owning data and actions | Consistent semantics with no import of standalone data into paired mode | Separate pickers drift. A connector registry adds needless state. |
| Files creates ordinary independently labeled documents in a single atomic operation | Existing toggles and citations survive and users can exclude one note | An implicit group would invent a hierarchy. Use Folder for one collection. |
| Keep replacement and paired root management separate from Add | Users can abandon a new draft safely and stale data is still withdrawn promptly | A universal preview would silently prune existing results or require a new server contract. |
| Keep tab-only storage | No implicit disk grant, telemetry or new data retention | Persistent copies need additional approval, security and deletion design. |

Share markup and behavior only. Scope CSS to the dialog, explicitly override full-width inputs for radios and ensure hidden panels stay hidden. Use existing tokens and local icons. Serve only the exact new JS path in each applicable asset map with existing JS MIME, CSP, method and host controls. No wildcard files, arbitrary loaders, inline script or new API. Route dialog-local events before global teardown. No nested dialogs.

### Operation and confirmation

One active draft holds the chosen type, safe fields, reviewed items, pending work and a unique generation. Start empty. A source-type click changes presentation only. Picker activation, preview, test and publication are distinct intents. On switch clear configuration, text, file handles, proof, errors and DOM. Retain only harmless UI preferences such as a disclosure state. Reopening always starts blank. Disable autocomplete on sensitive inputs. Never store source drafts or contents in URLs, analytics, console, browser storage, layout preferences or external requests. Render all source data as inert text.

| State | Allowed transition | Invariant |
|---|---|---|
| Empty or editing | Choose, edit, remove pending, review or dismiss | No active source changes. Expose a specific unmet condition. |
| Checking | Bounded local reads and validation, abort or switch | No indexing. Preview counts are capacity estimates from existing validation. |
| Ready | Explicit primary activation, edit, switch or dismiss | Exactly one supported type, complete valid inputs, current authority, eligible set and review, sufficient capacity and idle workspace. |
| Processing | Report progress or stop | Consume confirmation once before awaiting. Keep candidates invisible to retrieval. |
| Stopped or failed | Correct and review again, or close | No implicit retry, publication, stale success or grant restoration. Uncertain cleanup blocks new work. |
| Published | Focus Sources | Commit once. Later closure cannot undo a committed source. |

Invalidate on edits, policy change, permission change, removal, scope or capacity changes, replacement, expiry, cancellation or close. Abort readers, clear timers, release references and detach listeners. Guard every callback including status, errors, focus and finally by operation identity, current dialog, mode, revision, policy and grant where applicable. A reused label or equal length is insufficient. At publication recheck invariants against actual current state, then install the complete result synchronously and invalidate dependent views. A stop accepted before this boundary wins even on the last item. After commitment offer normal removal. Delay recovery until prior work is fenced and cleanup is known. Never present an uncertain remote outcome as a rollback.

### Local inputs and budgets

1. **Files** accepts one picker result of 1–20 loose files. Reject excess before content reads. Proposed metadata bounds reuse the folder ceilings of 1,024 UTF-8 bytes per name and 128 KiB total. Require safe integer sizes, at most 400,000 bytes per file and 8,000,000 total (20 × 400,000). Validate original names and .md/.txt extensions case-insensitively before reading. Reject hidden selection paths masquerading as file names. Use existing privacy controls. A rename cannot resurrect an excluded item. Block confirmation until rejected rows are removed or corrected where safe. Do not silently skip or truncate. Reject malformed UTF-8, binary and empty content. Read serially, check byte count, retain inspected snapshots only, stop before retaining excess decoded text. Reuse abortable reads. Keep an 8 s wall limit per review and 9 s per confirmed build, including attempts that stall. No per-item deadline reset. Allow no background retry.
2. **Names and fidelity**. Validate trimmed, nonempty safe labels up to 120 UTF-16 units. For safe overlength names require explicit shorter labels. Keep exact trimmed uniqueness for ordinary documents per `validateDocuments`, enforce `checkLabel` normalized folder, child and suspended reservations. Warn on lookalike ordinary names. Resolve exact duplicates by explicit rename or removal. Preserve original generated classification across edits. Use fatal UTF-8 decoding with BOM retained, and preserve inspected CRLF, spacing and Unicode independent of textarea normalization until deliberate editing. Reinspect before derived use and publication. Mask protected spans according to policy. Cite only the reviewed result.
3. **Paste Text** uses the same safe label, inspected text, nonempty and budget checks. Keep drafts on recoverable validation failures, including capacity, without retaining forbidden content. Preserve meaningful whitespace. An edited file remains one ordinary document marked as edited in review.
4. **Capacity**. Project all retained candidates once through existing selection validation against current documents. Count disabled documents and each stored child toward 20 slots and 100,000 UTF-16 units, reserve existing suspended slots, count only enabled passages toward 1,000. Validate a folder on its own as well. Keep Studio document limits visible and effective even when search is narrower. Never evict a source, change a graph limit or widen scope to make room.
5. **Folder** keeps the exact curated export attestation, label and hierarchy checks, 1–2,048 files, 1,024-byte paths, 128 KiB path total, 8 MiB including skips, 400,000-byte text file, 8 s scan and 9 s build. Preserve the existing exclusion policy including content needing masking. Show reason counts only for excluded paths. Require at least one eligible child, approved bytes and ordered revision. Do not flatten or deduplicate repeated basenames in different directories. Reuse existing hashes, index, unchanged-child reuse and file-level citation logic. Retain no durable handles.

### Sources and paired boundaries

Render one row per ordinary document or group with name, kind, inclusion, status, known authorized count and last successful snapshot time when recorded. Show “This tab” and “Disk changes unknown” for browser copies. Keep indexing progress separate from searchable rows. Use details for paths, revision and provenance. Preserve retrieval mode, model destination and budget indicators. No invented freshness or record counts.

**Remove from context** means exclude, reversible through Include while current. **Discard tab copy** removes local content and derived state. **Withdraw access** is a distinct, explicitly confirmed authorized operation on the exact grant only where already supported. Explain scope and effect. A browser removal cannot delete original files, revoke another grant or change agent access. Preserve existing authorized prior answers on ordinary document deselection. Folder deselection still clears answers. On discard, suspension or loss of authority clear affected stale views, history, caches, citations and late disclosures. Never silently restore after expiry, revocation or uncertain cleanup.

Extend **Search only this source** to ordinary standalone rows using stable in-memory identity alongside existing group identity, without changing stored documents or citation names. Filter before ranking. Preserve a visible Only scope when adding or losing access. Missing or disabled targets yield an unavailable state until the user chooses an authorized scope. Do not rebind by name, list position or similar bytes. Existing enabled graph limits still apply. Refresh is explicit for eligible sources. Folder picker dismissal before replacement does nothing. Receipt suspends immediately, invalidates evidence and requires fresh review of additions, modifications, deletions and unchanged children. Cancellation after that leaves the old snapshot unavailable. Retry by re-selection.

Paired choices derive from current server capabilities. Keep original all-root preview and indexing, explicit withdrawal warning and search-only access. No per-root Add, post-filter, shadow session or automatic preview. The existing synthetic PostgreSQL session retains its distinct workflow. Any future inline activation would first require verified abandonment of completed reviews. Show the configuration summary and guide an authorized operator to existing fixture controls outside the draft, without sending a request. Keep activation and withdrawal under their existing controls. See [interaction](interaction.md) for fields and [verification](verification.md) for interface examples.

### Lifetime and separate follow-up

| Object | Lifetime and authority |
|---|---|
| Browser copy and index | Current tab only. Reload clears both. |
| Named definition | Browser label alone conveys no durable identity. Existing operator catalogs describe separately approved roots. |
| Persistent source | Requires explicit continuing authority and current policy checks outside the tab. |
| Persistent index | Existing authorized catalog revision only. Revalidate before use. No conversion of browser bytes. |
| Active selection | Transient Include and Only state. Grants and saved names never auto-select. |

Smallest follow-up for existing catalog-backed sources is explicit reopen of a previously approved operator definition through the current pairing flow, with fresh validation and manual inclusion. For browser-only collections separately review an opt-in saved label and safe selection rules in approved storage under [ADR 0009](../../../docs/adr/0009-postgresql-only.md), with owner, retention, deletion and re-selection. This would retain a definition only. Retaining bytes, handles, child inventory or indexes requires separate design and consent. No new store here.

## Risks / Trade-offs

Atomic batches require removing invalid rows before proceeding. Give row-specific guidance and recompute live. A modal can obscure progress on small screens. Keep actions reachable and verify real layouts. Browser-only copies cannot detect edits on disk. Say so explicitly. Paired availability may be limited to guidance. Keep authorized actions directly reachable without expanding authority.

## Migration Plan

Deliver local Add first, then Sources management, then the paired availability presentation. Validate each independently before combining. Recheck other active deltas and asset allowlists before touching shared paths. No migration or automatic rollout. If a slice regresses, stop work, cancel disposable operations and restore only its reviewed UI, asset mappings, tests and help as a consistent set on a fresh local run. Warn before any reload that would clear tab data. Preserve evidence, unrelated edits, withdrawn state and production holds. Never reverse a grant or restore an index as part of UI rollback.
