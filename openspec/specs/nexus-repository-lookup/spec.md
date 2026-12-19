# nexus-repository-lookup Specification

## Purpose

Return verifiable excerpts from operator-selected Git files at a pinned commit even as the working tree changes.

## Requirements

### Requirement: Operator-pinned repository evidence

Nexus SHALL search only selected operator-approved Git files at their configured full commit, preserving the existing query interface and evidence checks.

#### Scenario: A branch advances

- **WHEN** a repository file is pinned to commit A and the branch advances to B with further working-tree edits
- **THEN** an exact symbol query returns only matching passages from A, with the approved relative path, commit, symbol, original digest, line and byte range

#### Scenario: Missing or disallowed input

- **WHEN** a caller tries to override the path or revision, the catalog changes, or a selected object is unavailable or unsupported
- **THEN** the request fails without partial results, private path disclosure, network access or working-tree fallback

#### Scenario: Existing sources and transports

- **WHEN** equivalent selections run over MCP stdio, HTTP and Python
- **THEN** results agree, plain files retain live behavior without Git metadata and non-identifier Git matches omit the symbol
