# One Add Source dialog for Nexus

## Why

Someone with two notes and a project folder currently has to discover separate forms, repeat a single-file import and work out which sources the running workspace can use. A single choice with an explicit review makes adding several sources routine and shows when access needs an operator.

## What Changes

- Put Files, Folder, Git Repository, Database, Website and Paste Text in one accessible selector. Open with nothing selected. Explain unavailable choices without requesting access.
- Publish only through **+ Add to context**. A single Files selection can add several independent documents atomically. Folder remains one named collection with child citations. Preserve paste and editable file previews.
- Make current inclusion, narrower search scope, freshness, recovery and removal clear in Sources. Keep irreversible withdrawal and replacement separate from adding.
- Reuse paired review only within its actual authority. Keep combined root operations explicit, database fixtures labeled and live connectors closed. Ship local imports first.
- Defer persistent definitions, new formats, remote access, live databases and website ingestion to separate approvals.

## Capabilities

### New Capabilities

- `nexus-source-manager` covers the single-choice dialog, atomic multi-file admission and visible management of approved sources across workspace modes.

### Modified Capabilities

None. Preserve `nexus-cw-import`, `nexus-folder-collection`, `nexus-cw-sources`, privacy, retrieval, bridge, CLI and agent contracts. Their existing rules continue to govern each operation.

## Impact

Local evaluation only. Change the existing Nexus browser entry points, scoped styles, private browser logic, exact static asset lists if needed, tests, help and traceability. No new dependency, public operation, stored format, grant, backend, model or provider. Production holds remain. See [design](design.md), [interaction examples](interaction.md), [acceptance](verification.md) and [review boundaries](review.md).
