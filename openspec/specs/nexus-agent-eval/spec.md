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

### Requirement: Independent evidence journey

The local evaluation SHALL let a reviewer repeat a pinned Git keyword search through the checkout launchers, loopback HTTP, Python, MCP stdio and Nexus. It MUST compare the opened citation with the approved original and report missing or divergent observations. Agent and browser access MUST require independent operator grants.

#### Scenario: Inspect a verified match

- **WHEN** the operator independently approves the same synthetic revision for both audiences and searches for the known fact on all five interfaces
- **THEN** the real Windows and Linux launchers and the three agent transports agree on the lexical result, claim links, warnings and source identity
- **AND** opening the Nexus citation by keyboard shows the same relative Git path, full commit, source digest, one-based line, half-open UTF-8 range and verbatim passage, including correct offsets after Unicode and CRLF
- **AND** closing the citation restores focus to its trigger

#### Scenario: Reject a misleading comparison

- **WHEN** a client is absent, the browser citation was never opened, or one returned range is shifted even though the displayed words agree
- **THEN** the evaluation identifies the affected interface and reports the missing or mismatched observation without claiming parity or exposing private data

#### Scenario: Explain a genuine miss

- **WHEN** the reviewer searches first for an absent identifier and then a term found only outside the approved selection
- **THEN** each agent result reports `insufficient_evidence` with an empty answer, claims and evidence, and each launcher emits one JSON result with exit 0
- **AND** Nexus clears prior results and announces no matches with a retry option, without revealing whether the term exists elsewhere

### Requirement: Independent withdrawal and safe recovery

The local evaluation SHALL demonstrate how a first-time operator distinguishes no match, denied access and unavailable input, restores an authorized read and ends the session without granting new scope. It MUST withhold unverified evidence and keep retrieval separate from model disclosure and permission to act.

#### Scenario: Withhold unapproved evidence

- **WHEN** a browser user has access but an agent requests an ungranted source ID
- **THEN** the launcher exits 3 with empty stdout, HTTP and Python report 404 and MCP returns a tool error without structured evidence
- **AND** no response identifies a hidden source or suggests that the browser can authorize the agent

#### Scenario: Recheck each grant

- **WHEN** the operator withdraws the browser grant after a match and the reader tries to check that citation
- **THEN** the browser refuses the old citation and a repeat authorized agent search still succeeds
- **AND** in a separate run withdrawing only the agent grant prevents further agent reads while the authorized browser can still verify the passage

#### Scenario: Repair a missing catalog

- **WHEN** a script points the launcher at a missing catalog with redirected input
- **THEN** it exits 3 without prompting, emits only a safe diagnostic on stderr and neither creates a grant nor falls back to another catalog
- **AND** following the guide to select the original approved catalog and companion index restores the same verified hit without editing JSON

#### Scenario: Recover after interruption

- **WHEN** the local client loses its connection or exceeds the test deadline before a result is verified
- **THEN** the evaluation reports failure or incomplete verification, releases owned resources and never substitutes a previous answer or widens access
- **AND** the operator can use local help, check the approved selection and retry in a fresh authorized session without a model or external service
