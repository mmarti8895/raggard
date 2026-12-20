# nexus-incremental-indexing Specification

## Purpose

Reuse keyword counts for unchanged Git files when refreshing an approved catalog and preserve the evidence returned by scoped queries.

## Requirements

### Requirement: Incremental keyword snapshots
The local operator SHALL be able to create and refresh a bounded persistent keyword index for explicitly approved larger Git catalogs.

#### Scenario: Only changed content is indexed
- **WHEN** an operator reuses a prior catalog after a commit adds, changes, removes or excludes files
- **THEN** unchanged blobs in the same scope reuse their counts, new and modified blobs are indexed, absent sources leave the new snapshot and repeated builds at the same pin are deterministic

#### Scenario: Scope and publication
- **WHEN** selection is invalid, reuse belongs to a different principal or checkout, an output already exists or a budget is exceeded
- **THEN** creation fails without overwriting a grant or exposing a partial selection

### Requirement: Scoped search
The shared engine SHALL use only explicitly selected current Git sources and preserve rankings and citations across MCP, HTTP and Python.

#### Scenario: Index independence
- **WHEN** a client queries an indexed catalog of more than 20 files
- **THEN** selected queries retain the same evidence and limits as ordinary search, including when the derived index is missing or damaged

#### Scenario: Revoked access
- **WHEN** the active catalog changes or a selected Git object is unavailable
- **THEN** an existing reader denies the query without returning cached or partial evidence
