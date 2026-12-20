## Why

Static Nexus uses a restrictive content policy. Its bearer-protected agent HTTP server rejects browser Origin headers. A browser cannot safely reuse that endpoint.

## What Changes

After contract approval, add the isolated launcher and read-only query adapter. Recheck permissions at release and on citation access. Document launch, teardown and failure handling.

## Capabilities

### New Capabilities

- `nexus-cw-bridge` lets a local evaluator connect an opt-in local workspace to the engine.

## Impact

RG-EVAL-CW-BRIDGE contributes component evidence for CW-04, CW-06, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#bridge) for decisions, checks and exclusions.

Expected starting points include `nexus/server.mjs`, `nexus/agents/query.mjs`, `nexus/tests/server.test.mjs`, `nexus/tests/http.test.mjs`, `nexus/tests/browser.mjs`.

Additional planned paths include `nexus/connected.mjs`, `nexus/workspace-openapi.json`, `nexus/app.mjs`, `nexus/tests/connected.test.mjs`.
