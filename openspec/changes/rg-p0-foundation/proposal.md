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

Under [ADR 0015](../../../docs/adr/0015-phase-zero-qualification.md), extend the local checks to v1 domain and transport contracts, a frozen development build and CI. Verify local issuer integration. Preserve existing Nexus API behavior and all production gates.
