## ADDED Requirements

### Requirement: Bounded request
The local domain SHALL reject identity, missing scope, invalid encoding and any attempt to increase the current budget.

#### Scenario: Scoped request
- **WHEN** an authorized adapter supplies the example PRD query and trusted limits
- **THEN** the domain returns immutable reduced limits and requires explicit source IDs

### Requirement: Evidence binding
The local evidence boundary SHALL require current access and matching original source bytes for every release.

#### Scenario: Pending release
- **WHEN** a permission, source version or locator changes before release
- **THEN** the prior evidence fails closed

### Requirement: Foundation promotion
The production foundation SHALL retain the complete contract, traceability, CI and transport parity requirements.

#### Scenario: Partial implementation
- **WHEN** only local contract tests pass
- **THEN** release and production readiness stay blocked

### Requirement: Local interface qualification
The foundation SHALL verify shared v1 contract shapes and transport controls in a locked development build without enabling unqualified operations.

#### Scenario: Untrusted invocation
- **WHEN** a request lacks the required scope, identity, revision or idempotency key
- **THEN** the adapter rejects it before any operation runs and excludes privileged metadata from public results.
