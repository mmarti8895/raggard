## Why

Nexus currently requires a browser to use its local extractive engine. Engineering agents need to ask the same question from MCP, HTTP and Python and check the exact source bytes.

## What Changes

- Add an operator-configured, read-only local evaluation profile around the existing engine.
- Expose one bounded operation over MCP stdio, authenticated loopback HTTP and a Python client.
- Compare results across transports and verify evidence after edits and removal.

## Capabilities

### New Capabilities

- `nexus-agent-eval` covers the isolated local query prototype.

## Impact

The owner approved this prototype separately from production. No platform choice, dependency adoption, paid runs, provider calls, product API commitments, remote listeners or production gate changes.
