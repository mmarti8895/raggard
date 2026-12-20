## Context

An indexed grant currently stops at 128 Git files. A developer needs to search every eligible file in the selected tree, including those beyond the first batch, without waiting for a model.

## Goals / Non-Goals

Search a whole Git tree and a local folder in an isolated single-operator evaluation. No remote clone, writes to sources, executable ingestion or silently partial index. Keep current per-grant, request and per-query materialization limits. On oversized input segment by section with original ranges or report a recoverable failure. Reuse only unchanged authorized content. Deny affected access immediately on removal.

## Decisions

Expose only operator-approved local checkouts pinned to a full commit and explicitly granted read-only folder roots. Preview inclusion, omissions and one-time versus refreshable access before confirmation. Respect nested ignores, exclude binary, generated, private and unreadable content and skip links and submodules. Keep folder identity and version distinct from Git. Partition a bounded snapshot into verified batches, rank globally and materialize only verified winners. Apply aggregate ceilings and the original query deadline. Publish atomically after validating version, authorization and complete coverage.

## Dependencies and approval

Require accepted evidence from [bridge](../2026-12-20-nexus-cw-bridge/tasks.md). Obtain owner approval for the connector scope, any new grant or index layout and local API changes before implementation. The owner approved this scope on December 19, 2026. OpenSpec readiness reports artifact availability only.

## Risks and verification

Use a temporary real Git checkout and a separate folder. Search the last file, inspect its location, change and withdraw files and reopen a saved citation with the model off. Record confirmation to last eligible file searchable using the [shared review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
