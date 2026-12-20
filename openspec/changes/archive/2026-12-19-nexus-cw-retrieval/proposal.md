## Why

A heading can rank above the line that actually answers a question. The existing indexed Git query path lets us evaluate support before adding chat or a new connector.

## What Changes

Add the reproducible two-corpus support test, then implement bounded selection against current grants. Measure recall at three, support, calls, latency and serialized size.

## Capabilities

### New Capabilities

- `nexus-cw-retrieval` lets a local evaluator find supporting lines across local catalogs.

## Impact

RG-EVAL-CW-RETRIEVAL contributes component evidence for CW-06, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#retrieval) for decisions, checks and exclusions.

Expected starting points include `nexus/engine.mjs`, `nexus/agents/query.mjs`, `nexus/agents/keywords.mjs`, `nexus/tests/query.test.mjs`, `nexus/tests/parity.mjs`.
