# nexus-repository-search Specification

## Purpose

Let clients search an entire approved Git index by keyword when they explicitly select repository scope.

## Requirements

### Requirement: Explicit indexed repository search
Nexus SHALL accept explicit repository keyword scope on the existing MCP, HTTP and Python query interfaces and preserve ID-based requests.

#### Scenario: Repository hit
- **WHEN** the sole relevant passage occurs beyond the first 20 approved Git files
- **THEN** all clients return the same verified pinned evidence without caller-provided source IDs

#### Scenario: Global ranking
- **WHEN** several files match a keyword
- **THEN** use corpus-wide BM25 and deterministic ties, verify the best three passages from their pinned sources and return them in rank order

#### Scenario: No implicit scope
- **WHEN** scope is missing without IDs, invalid, mixed with IDs or navigation, or used for exact lookup
- **THEN** reject the request without broadening the search

#### Scenario: Incomplete or revoked access
- **WHEN** the active grant changes, the index is incomplete or an approved Git object is stale, unavailable or unverifiable
- **THEN** withhold all repository results including on otherwise empty searches

#### Scenario: No hits
- **WHEN** valid terms match no approved passage in a verified index
- **THEN** return insufficient_evidence and no claims or citations
