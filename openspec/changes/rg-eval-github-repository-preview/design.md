## Context

GitHub identifies the project in this example. Git objects in a local checkout supply the bytes. The configured origin name describes the sample and cannot prove ownership, remote state or access. A local commit can be ahead of or unrelated to a remote branch. Keep both concepts visible.

## Goals / Non-Goals

Let an authorized operator inspect a precise local snapshot of a GitHub project before creating any grant. Reuse local Git protections and path validation. No connection to GitHub, remote branch resolution, workspace mutation, import, cross-root preview, new public transport or agent operation.

## Decisions

1. Start with an operator-only evaluation surface. Accept only a separately approved local checkout and explicit allowed paths. Derive the repository label from approved configuration. Never display raw origin URLs, credentials or absolute local paths. A pasted URL supplies no authority and cannot start a fetch. The first case is mmarti8895/raggard under docs/requirements at the pinned revision in evidence/results.md.
2. Honor the supplied authorized full pin. Resolve local HEAD once only when the grant permits that choice and no pin was supplied. Use nexus/agents/git.mjs listGitTree with the explicit pin and scope. Keep existing no-fetch, no-replacement, timeout, object type, metadata and policy controls. Reject missing objects, ambiguity and unavailable scope. Never substitute an unpinned working file. Inspect allowed files using verified regular blobs and existing disclosure rules before rendering any names.
3. Show the exact pin, safe path hierarchy, distinct duplicate basenames and aggregate exclusion reasons. Use the same selection conventions as the [folder design](../rg-eval-folder-tree-selection/design.md). Share presentation only. Calculate limits using the Git consumer's own verified limits. Folder passage totals in the sample apply exclusively to the simulated folder import.
4. Bind review to an authorized checkout identity, current authorization generation, immutable commit and ordered selected path and object identities. A changed checkout, scope or generation invalidates the review. Show a moved HEAD separately from historical pin validity. Require explicit choice to continue with the still-authorized historical pin or start fresh review. No automatic advance.
5. Produce a local read-only selection summary only. Never call the all-root paired preview for this workflow. An existing catalog operation must independently preview and confirm its own exact inputs. Where exact subset transfer cannot be guaranteed, stop at the summary. No grant, file update or authority expansion on review or cancellation.

## Risks / Trade-offs

This approach works offline and preserves operator control. It cannot discover repositories, list upstream branches or fetch a missing commit. A direct GitHub connector needs a separately reviewed read-only identity and installation scope, destination restrictions, disclosure policy, rate and byte budgets, expiry, revocation, audit and snapshot consistency. No credentials requested.

## Migration Plan

Reconcile overlapping chooser and authority work before implementing. Use an isolated local operator prototype first. Keep existing paired review and agent interfaces unchanged. Roll back by removing the local preview entry point. No converted grants or stored data.
