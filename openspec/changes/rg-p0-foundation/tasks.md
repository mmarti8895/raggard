## 1. Private domain boundary

- [x] 1.1 Implement immutable query and budget records for the local PRD example. Test strict decoding, scope, deadline and reduction-only overrides against trusted defaults and zero paid cost. Verify deterministic request schema drift checks.
- [x] 1.2 Implement immutable evidence binding and verify source hash, version, locator and current access at handoff, including revocation, cross-tenant and stale-version denials.
- [ ] 1.3 Verify all remaining foundation records, bounded schemas, public transport equivalence, locked build and CI against approved contracts before any full component sign-off.

## 2. Local contributions to 1.3 under ADR 0015

These steps follow 1.1 and 1.2. They cannot promote 1.3 on their own. Use the parent requirements and record commands in qualification.md.

- [ ] 2.1 Pin a Python 3.12 development lock and exercise frozen installation, build, lint, type, schema and test stages locally. Prepare least-privilege CI.
- [ ] 2.2 Generate bounded v1 record schemas, OpenAPI and MCP descriptions from typed interfaces. Verify drift and cross-transport behavior after 2.1.
- [ ] 2.3 Verify local issuer-bound API identity with synthetic access tokens, separate permissions, expiry and rotation. Keep browser sessions isolated.
