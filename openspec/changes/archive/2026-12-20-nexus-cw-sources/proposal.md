## Why

An indexed grant currently stops at 128 Git files. A developer needs to search every eligible file in the selected tree, including those beyond the first batch, without waiting for a model.

## What Changes

Implement confirmed preview, versioned batches, progress, cancellation, retry and safe invalidation. Test ranking across batches, duplicate paths, grant changes and folder refresh.

## Capabilities

### New Capabilities

- `nexus-cw-sources` lets a local evaluator search a whole Git tree and a local folder.

## Impact

RG-EVAL-CW-SOURCES contributes component evidence for CW-01, CW-04, CW-06, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#sources) for decisions, checks and exclusions.

Expected starting points include `nexus/agents/onboarding.mjs`, `nexus/agents/git.mjs`, `nexus/agents/keywords.mjs`, `nexus/agents/query.mjs`, `nexus/app.mjs`, `nexus/tests/onboard.test.mjs`, `nexus/tests/index.test.mjs`, `nexus/tests/browser.mjs`.

Additional planned paths include `nexus/connected.mjs`, `nexus/workspace-openapi.json`, `nexus/agents/folder.mjs`, `nexus/tests/folder.test.mjs`.
