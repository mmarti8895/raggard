# Review and refresh local sources

## Why

An operator can publish a new catalog while an old reader still has access. In a paired workspace, a preview can already narrow search results while the screen still shows an earlier revision. People need to know which files are searchable and which audience has access before they confirm changes.

## What Changes

- Let an operator inspect one explicitly selected local grant, check its index and compare its pinned selection with a proposed Git revision. Explain the difference between a commit and unsaved or uncommitted edits.
- Give the operator an explicit way to withdraw the active path before using the existing publisher for a fresh grant. Preserve ordinary publication, refusal and query behavior.
- Extend the paired workspace's file review. Separate searchable files from proposed additions, edits and removals. Show what happens on cancellation, failure and retry.
- Verify that withdrawals take effect during reads and that approved readers recover only on fresh authority. Keep read-only clients independent of the browser.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `local-cli` gains operator inspection, comparison and withdrawal requirements.
- `nexus-cw-sources` gains review, accessible progress and revocation requirements for paired roots.

## Impact

The proposed public additions are a local `sources` command and one opt-in response on the paired workspace progress operation. Both require explicit review. Existing requests, agent tools, durable formats and credentials stay unchanged. No global inventory, connector, model, production service or runtime dependency. See the [scope and alternatives](design.md), [contracts](interfaces.md), [verification plan](verification.md) and [prerequisite record](review.md).
