# nexus-cw-bridge Specification

## Purpose

Give the local browser workspace temporary read-only access to an approved Git catalog while keeping agent credentials and the offline interface separate.

## Requirements

### Requirement: Use an approved session
The local workspace SHALL isolate connected mode on loopback with a scoped expiring session and server-selected grants.

#### Scenario: Use an approved session
- **WHEN** an operator starts the separate loopback workspace with one approved Git catalog
- **THEN** a same-origin session can search the pinned fixture and inspect an authorized citation without providing paths or agent credentials

### Requirement: Deny invalid access
The local workspace SHALL reject requests outside the trusted session and enforce source policy on the server.

#### Scenario: Deny invalid access
- **WHEN** a request lacks a valid session, has an invalid host or origin, or asks outside the grant
- **THEN** it fails before reading source content and no cross-origin access, path or secret is disclosed

### Requirement: Keep existing surfaces isolated
The local workspace SHALL preserve isolation of the offline UI and agent service across connected sessions.

#### Scenario: Keep existing surfaces isolated
- **WHEN** the workspace closes or its grant is revoked
- **THEN** later evidence access fails, the static UI stays offline and the agent HTTP tests still reject browser-origin requests
