## Why

Browser sessions support three search modes but the independent agent catalog only supports hybrid search for indexed repositories. The owner approved extending local retrieval APIs and CLI access with separate grants.

## What Changes

Allow callers to select keyword, vector or hybrid ranking for explicit IDs. Provide a dedicated local query command through the existing Python loopback client.

## Capabilities

### New Capabilities

- `local-agent-retrieval` — Explicit mixed-file search on local transports.

### Modified Capabilities

None. Existing requests keep their behavior.

## Impact

Nexus agent query, MCP discovery, HTTP documentation, Python, CLI and parity tests. No remote provider or browser authority.
