## Why

The local implementation path needs a safe internal boundary before identity, policy and budget adapters can share requests.

## What Changes

Implement the approved PRD query example, trusted budget ceilings and evidence validation under RG-P0-FOUNDATION in the local profile only.

## Capabilities

### New Capabilities

- `p0-foundation` — Private domain records with repeatable schema checks.

### Modified Capabilities

None.

## Impact

Local Python contracts, schema checks and tests. No live endpoints, new production dependencies or changed Nexus API.
