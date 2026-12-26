## Why

Nexus checks the entire curated folder against available capacity before showing its tree. A user who needs only two files has to prepare another export. In [Raggard's sample](evidence/results.md), the two PRDs fit together. The full set would exceed the passage limit.

## What Changes

- Show an expandable tree of eligible paths before the operator approves a new folder. Start with none selected. Select files, a whole subtree or all eligible children. Show mixed branches.
- Recalculate selected files, bytes, stored units and passages with every edit. Keep the tree usable when an otherwise safe subset exceeds the available budget.
- Approve one complete subset. Keep child identity and citations tied to those exact bytes. On replacement require fresh review, with no automatic inclusion of future siblings.

## Capabilities

### New Capabilities

- `nexus-folder-tree-selection` adds selection within a bounded, privacy-reviewed export.

### Modified Capabilities

None. Preserve nexus-folder-collection safety, retrieval, replacement and authorization guarantees. No changes to paired review or to managing sources after import.

## Impact

Planning only. [Try the offline review](evidence/preview.html). Future work overlaps rg-eval-unified-source-manager's folder UI. Require a reviewed integration point and separate approval first. No backend, dependency, public API, account, grant, persistence or limit change.
