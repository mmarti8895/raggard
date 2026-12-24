## Context

In nexus/app.mjs, folderDialog calls scan, capacity and compare before drawing review. nexus/collection.mjs also enforces stored units and slots while inspecting every file. This prevents a user from reducing an otherwise safe selection. compare consumes previous state. Repeating it on each click would change the basis for later diffs.

## Goals / Non-Goals

Choose any eligible subset within the existing bounded export, including when all eligible files together exceed available tab capacity. Preserve folder identity and explicit publication. Exclude paired roots, remote connectors, larger scans, retained handles, auto-refresh and Priority 2 work.

## Decisions

1. Inspect before showing names. Keep the curated-export acknowledgment, name and policy gates. Validate the complete hierarchy before reads. Preserve the 2,048-file, 8 MiB including skips, 1,024-byte path, 128 KiB path total, 400,000-byte candidate and eight-second scan bounds. Refuse ambiguity or an unverifiable export as today. Filtering rejected paths after rendering would disclose private names.
2. Propose a bounded metadata pass. Inspect eligible candidates serially with the existing privacy rules. Retain safe path, file reference for this review only, byte count, digest, UTF-16 units and passage count. Release inspected text between files. Do not keep an oversized draft to enable a smaller selection. Preserve hard per-file safety limits. Show excluded counts by safe reason only. Bound or iteratively traverse deep paths.
3. Represent selection as a set of validated relative paths in one review generation. Derive mixed checkboxes from eligible descendants. Expand independently from selection. Use native buttons and labeled checkboxes, unique full-path accessible names, reachable footer, visible focus, status and concise corrections. Collapsing a branch preserves its selections. Discard a stale generation, including its handlers and pending reads.
4. Keep transport and admission distinct. Apply the existing capacity rules to selected items only, including stored disabled content and reserved slots. Measure passage counts for the group alone and combined enabled documents. Check actual content with capacity again before release. Keep the 20-slot, 100,000-unit and 1,000-passage limits. Show which limit failed and by how much without silently truncating.
5. On explicit approval freeze the selected ordered paths. Re-read only those files under a bounded deadline within the existing nine-second build budget. Verify identity, size, digest, eligibility, current consent and capacity. Derive folder-v1 over selected path, size and digest tuples in canonical order. Publish once or discard all. Keep unselected content out of the index, history, citations and agent surfaces. A changed review requires new approval.
6. For refresh keep suspension on receipt and preserve dismissal semantics. Start a new review with nothing approved. Compare selected paths against the prior approved subset, distinguish deselected files from records absent in the new export and require explicit confirmation of removals. Compute proposed differences without mutation. Consume previous reuse state once at commit. Recheck suspended reservations and explicit retry.

When a cancelled refresh has already cleared the comparison baseline, the suspended folder stays unavailable. On retry, explain that the prior membership is unavailable and require explicit approval of a complete rebuild. Show only the new selection. Do not invent removal, unchanged or reuse counts.

## Risks / Trade-offs

Reading twice adds work. Test slow storage, hard deadlines and cancellation at both reads. Do not extend deadlines or weaken privacy to meet performance targets. The [prototype](evidence/preview.html) only models measured safe metadata. It cannot establish access, inspection or publication safety.

## Migration Plan

Before implementation recheck the active chooser contract, reconcile shared files with its owner and request approval for this separate change. No change to stored data. Roll back by withdrawing the new picker as a unit while preserving reviewed snapshots and the previous validated import path.
