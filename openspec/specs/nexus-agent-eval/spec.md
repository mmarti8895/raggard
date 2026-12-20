# nexus-agent-eval Specification

## Purpose

Give MCP, HTTP and Python clients consistent local search results, verifiable citations and explicit uncertainty.

## Requirements

### Requirement: Local query parity
The local profile SHALL return the same scoped evidence and uncertainty over MCP stdio, loopback HTTP and Python.

#### Scenario: Verify a match
- **WHEN** a client queries an allowed source
- **THEN** the selected excerpts match the source bytes at the returned offsets and identify its digest

#### Scenario: Fail closed
- **WHEN** a request omits source selection or names an unavailable source
- **THEN** the operation returns an error without disclosing document contents

#### Scenario: Missing evidence
- **WHEN** no selected passage matches
- **THEN** all adapters report insufficient evidence without a generated answer
