## Why

Use mmarti8895/raggard as the GitHub test project. The standalone Git Repository option is paired-only. Existing paired review covers all approved roots and may prune stale results. It cannot act as a harmless repository picker.

## What Changes

- Propose a read-only, operator-local preview for a GitHub repository that already has an approved local checkout. Show repository identity, checkout provenance, full commit, permitted paths and selected files.
- Test against the Raggard checkout at the [verified commit](evidence/results.md). Select files or subtrees and review a bounded selection before proceeding to a separate existing operator workflow.
- Keep a direct GitHub service connection as a separate decision. No remote listing, branch fetch, credentials, automatic clone, inference of rights from origin, catalog overwrite or approval of a broad root.

## Capabilities

### New Capabilities

- `nexus-github-checkout-preview` identifies a configured checkout and previews a pinned, authorized subset without mutation.

### Modified Capabilities

None. Preserve the current Git catalog, paired root review, approval and withdrawal contracts.

## Impact

Planning only. This is a separate local evaluation proposal. It neither enables Git in the standalone chooser nor starts Priority 2 or 3. Live provider access, public API changes, new dependencies and authentication all need separate decisions.
