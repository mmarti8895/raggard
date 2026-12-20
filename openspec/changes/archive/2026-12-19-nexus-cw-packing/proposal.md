## Why

Removing all spaces destroys code and quoted strings. The local engine can prove faithful packing on authorized fixtures before a model is selected.

## What Changes

Implement the internal serializer and source mapping with a supplied counter. Cover malformed structured input, overlapping spans and masked records.

## Capabilities

### New Capabilities

- `nexus-cw-packing` lets a local evaluator pack compact evidence without corrupting originals.

## Impact

RG-EVAL-CW-PACKING contributes component evidence for CW-02, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#packing) for decisions, checks and exclusions.

Expected starting points include `nexus/engine.mjs`, `nexus/tests/engine.test.mjs`, `nexus/tests/query.test.mjs`.
