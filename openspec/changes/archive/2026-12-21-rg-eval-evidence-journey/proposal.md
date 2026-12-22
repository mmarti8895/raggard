# Proposal

## Why

A reader should be able to check an agent's answer in Nexus and tell an empty search from a missing catalog. Existing tests compare four clients and exercise the launcher separately, so they cannot show that one first-run procedure works across all five with independent permissions.

## What Changes

- Extend the local evaluation to run the actual Windows and Linux launchers alongside loopback HTTP, the Python client, MCP stdio and a keyboard-operated Nexus session.
- Reuse the indexed Git fixture. Check one cited line against original UTF-8 bytes, one absent identifier and one excluded-only term. Verify denial, independent withdrawal and recovery from a missing catalog.
- Provide a first-run guide and one repeatable comparison with per-interface evidence. A missing client leaves that result unverified.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `nexus-agent-eval` gains end-to-end evaluation requirements for independently authorized human and agent reads, including launcher recovery. Existing query contracts stay intact.

## Impact

Only card 01 is proposed for review. Extend `nexus/tests/parity.mjs`, its test fixtures and the existing guides. Record review evidence and link it from the canonical task records during approved work. No service, runtime dependency, API, schema, permission, ranking, storage or model change. A defect requiring a wider edit needs a separate decision.

See the [design](design.md), [delta](specs/nexus-agent-eval/spec.md), [tasks](tasks.md), [verification plan](verification.md) and [dependency analysis](roadmap.md). The [planning record](todo.md) and [decision log](decisions.tsv) explain the scope. No implementation, Hermes registration or production acceptance is authorized here.
