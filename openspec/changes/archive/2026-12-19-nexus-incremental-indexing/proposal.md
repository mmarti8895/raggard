## Why

An operator can currently register only 20 files and every keyword search tokenizes the text again. The approved local evaluation should let a larger repository reuse work after a commit while every query stays explicitly scoped.

## What Changes

- Extend Git onboarding with optional private keyword indexing and incremental reuse from a prior reviewed catalog.
- Exclude removed and revoked paths from new snapshots and honor current grants before reading and releasing results.
- Document how to build, refresh and query the catalog through existing local clients.

## Capabilities

### New Capabilities

- `nexus-incremental-indexing` covers reusable keyword counts for approved Git files.

## Impact

RG-EVAL-NEXUS-INDEX builds on verified onboarding at d7ca03e and provides partial evidence for FR-02, FR-03, FR-04, FR-08 and FR-09. No public client schema changes, new dependencies, production storage, automatic sync, network discovery, vector search or broader query scope.
