# nexus-code-navigation Specification

## Purpose

Find definitions, direct calls and references in approved JavaScript and Python files at a specific Git commit.

## Requirements

### Requirement: Syntax-aware navigation

The local evaluation SHALL classify definitions, direct calls and other references in operator-approved, commit-pinned JavaScript and Python source when a navigation role is requested.

#### Scenario: Distinct roles
- **WHEN** source contains a declaration, a direct call, an ordinary name read and misleading comments, strings and member names
- **THEN** each role returns only its matching source lines and excludes lexical decoys

#### Scenario: Scope or parse failure
- **WHEN** a role, symbol or selection is invalid, an object is unavailable or parsing fails
- **THEN** the operation fails without exposing partial source, diagnostic details or silently switching to lexical search

#### Scenario: Evidence across transports
- **WHEN** a branch advances after an approved commit
- **THEN** MCP, HTTP and Python agree on the original matching lines, role, symbol, commit, path, digest and byte ranges

#### Scenario: Compatibility
- **WHEN** the selector is omitted or a navigation query finds no applicable code
- **THEN** ordinary queries retain their existing lexical behavior and missing navigation results report insufficient evidence
