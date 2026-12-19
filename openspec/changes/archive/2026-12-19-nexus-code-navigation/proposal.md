## Why

Commit-pinned lexical search includes comments and strings alongside real code. Agents need to ask where a named function is declared, where code calls it directly or where code uses its name as a value.

## What Changes

- Extend the existing evaluation query with an optional navigation selector for approved pinned JavaScript and Python files.
- Return the requested syntactic role alongside the existing symbol, commit, path and byte evidence. Keep lexical requests unchanged.
- Exercise the real MCP, HTTP and Python paths against synthetic committed source.

## Capabilities

### New Capabilities

- `nexus-code-navigation` provides local, syntax-aware code lookups.

## Impact

RG-EVAL-NEXUS-NAV depends on nexus-repository-lookup. The owner approved both languages, optional API fields and a pinned JavaScript parser. This is partial FR-07, FR-08, FR-09 and CORE-101 evaluation evidence. Production code navigation, LSP resolution and Phase 0 gates remain unchanged.
