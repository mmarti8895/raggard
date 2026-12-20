## Why

Agents need to find relevant passages without knowing file IDs in advance. The owner approved explicit repository keyword search across the approved indexed Git catalog in MCP, HTTP and Python. Existing ID-based queries must continue to work.

## What Changes

- Add an explicit repository selector on the existing local query operation.
- Rank all approved indexed passages and return verified evidence from pinned Git files.
- Document how to run and verify repository search and its limits.

## Capabilities

### New Capabilities

- `nexus-repository-search` covers bounded keyword retrieval across an operator-approved indexed Git catalog.

## Impact

RG-EVAL-NEXUS-SEARCH depends on incremental indexing at 4354440 and contributes partial evidence for FR-03, FR-04, FR-05, FR-08 and FR-09. No new dependencies, client-controlled paths, index writes, production policy changes, automatic discovery or browser changes.
