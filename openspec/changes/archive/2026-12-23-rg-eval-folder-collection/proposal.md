## Why

A user with two project folders full of identically named notes must add files one at a time or authorize a host directory. Let them choose a folder once, see exactly what will be searchable and trace an answer to the right file without granting continuing disk access.

## What Changes

- Add **Folder** alongside File and Paste in the local Nexus **Add source** dialog. Keep a named, in-memory snapshot of the approved Markdown and text files in this tab. Show each collection as one source with expandable relative paths.
- Preview eligibility, skips, sizes and capacity before one confirmation. Show progress and allow cancellation. Reject incomplete coverage rather than silently selecting a prefix.
- Search only the chosen collection through the current engine. Open a citation at the exact child, revision and byte range. Refresh by selecting again, reuse only verified unchanged work and withdraw a collection in one operation.
- Make the difference between a browser snapshot and the separately authorized connected folder clear at selection time. No automatic sync, directory handle retention, background access or agent exposure.
- Keep the current single-file and paste experience, host folder connection, lifecycle CLI and query clients compatible. No production registration, database, website, model or provider work.

## Capabilities

### New Capabilities

- `nexus-folder-collection` covers the named browser snapshot from selection through withdrawal, including child-level provenance and refresh by re-selection.

### Modified Capabilities

None. This additive behavior preserves existing import, privacy, retrieval and paired-source requirements. The connected workflow retains large-directory and filesystem responsibilities.

## Impact

The proposed edits are confined to the static Nexus UI, a small browser helper, its exact static asset entry, tests and documentation. Reuse current validation, ranking and evidence machinery. Keep local data in memory and keep the browser's network policy unchanged. No new dependency, API, persistent format or permission.

[Design](design.md) explains the alternatives and data boundaries. [Operator and interface contract](interfaces.md) shows the interaction. [Verification](verification.md) maps behavior to tests. [Review record](review.md) contains prerequisite checks and decisions. [Tasks](tasks.md) are pending explicit Prompt D approval.
