# local-agent-retrieval Specification

## Purpose

Let agents search approved Git and folder files together and receive consistent evidence through MCP, HTTP, Python and the CLI.

## Requirements

### Requirement: Local selection
The server SHALL restrict mixed retrieval to explicitly selected catalog IDs and operator-enabled modes.

#### Scenario: Independent grants
- **WHEN** a browser user selects a folder outside the current agent grant
- **THEN** no agent can read it through the browser and an ungranted ID fails closed

#### Scenario: Scoped ranking
- **WHEN** an agent selects authorized Git and folder files
- **THEN** only their current content contributes to ranking and citations, and stale grants or changed files invalidate the result

### Requirement: Interface parity
MCP, HTTP, Python and CLI SHALL return equivalent authorized results, with clear errors for invalid or unavailable operations.

#### Scenario: Offline vector request
- **WHEN** an explicit retrieval request enables vector search with a permitted local encoder
- **THEN** the interfaces return matching evidence and no lexical-only substitution

#### Scenario: Unsupported mode or missing model
- **WHEN** the mode is disabled or a required model is unavailable
- **THEN** the operation fails without revealing source content or credentials
