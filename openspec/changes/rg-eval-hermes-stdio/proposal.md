# Proposal

## Why

A Raggard user can [verify a citation across five interfaces](../rg-eval-evidence-journey/evidence/results.md). A Hermes user still needs a safe way to preview a connection, check what the agent actually read and disconnect without changing their everyday setup.

## What Changes

- Show how to launch the existing read-only MCP tool from Windows and Linux. Add a worked preview and recovery guidance to query help and Nexus Help & shortcuts.
- Document a disposable Hermes configuration and a minimal independent client example. Compare the original Git passage with the observed tool result, including a miss and refusal.
- Separate SDK compatibility, Hermes discovery and a real conversation in the evidence. Exercise cancellation and reconnection without reusing withdrawn access.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `nexus-agent-eval` gains requirements for optional client setup, scoped interoperability and recovery. The existing wire protocol and ranking stay intact.

## Impact

The proposed changes cover help text, guides, a client example and local evaluation tests. Hermes and its SDK stay external. No installation, HTTP listener for stdio, profile writer, new public command, model default, production dependency or change to grants. No automatic freshness claim.

[Design and alternatives](design.md) · [Requirements](specs/nexus-agent-eval/spec.md) · [Tasks](tasks.md) · [Walkthrough and checks](verification.md) · [Planning record](todo.md)

Only planning is authorized. The first runnable work after separate approval is offline. Live reads require fresh, reviewed synthetic access. A Hermes run also requires an isolated disposable environment and separate consent.
