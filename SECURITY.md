# Raggard security design and release policy

Status: proposed. No production security control is implemented or certified by this document. The complete [threat model](docs/threat-model/analysis.md) contains 42 abuse cases with owners, likelihood/impact, controls, residual risks and negative test oracles.

## Security invariants

Deny by default. Enforce least privilege, tenant isolation, per-node context isolation, current resource authorization, scoped memory, evidence provenance, auditability, shared execution budgets and credential isolation. Source connectors are read-only by default. Human approvals are deterministic control-plane operations. Model outputs cannot approve exceptions, mutate policy, execute remediation or grant resources.

Treat retrieved documents, source events, tool descriptions/results, predecessor fields and model output as untrusted data. Reviewed instructions are approved configuration under platform/tenant policy, never an independent authority. A signature proves identity under a trust policy, not safety.

The trusted computing base includes ingress authentication, policy, broker, evidence release, secret resolver, budget transactions, approval control plane, database roles and the selected OS isolation boundary. Host root and database superuser remain privileged residual risks. A Python type/handle is not a sandbox for arbitrary code.

## Enforced boundaries in the design

Every backend, cache, memory lookup, graph traversal, provider transfer and output display rechecks current authority. Pinned source/node versions never revive revoked rights. ACL observation records include authoritative revision, observed_at and finite expires_at. Local revocation commits deny before cleanup. Remote ACL observation lag is bounded by configured freshness and is reported separately. Missing/expired freshness denies access, including previews.

RLM stays disabled until a deployment-specific sandbox ADR and real worker breakout/budget tests pass. Specify UID, capabilities, syscall/mount/network policy, broker IPC, runtime assets and finite CPU/memory/process/disk/output/time limits. Interpreter-only tests cannot enable shared-tenant recursion. Third-party connectors never load into a privileged gateway process.

Operator profiles must specify finite body/schema/archive/page/preview/row/queue/DAG/context/process/storage/SSE bounds. Missing or unbounded required limits fail deployment validation. Preserve the PRD request defaults. Concrete extra ceiling values require representative workload/resource testing and an approved profile, rather than arbitrary numbers in a planning document.

Secret references bind tenant/source/version and destination. OAuth attempts bind principal/source/state/PKCE/redirect/issuer/resource/scope and expire once. Serialize refresh/rotation by credential revision. New dispatch cannot resolve a revoked secret version; in-flight requests are cancelled or their returned data withheld according to current policy. Secret bytes never enter model contexts, CLI arguments, ordinary configs, logs or plaintext backups.

Audit governed mutations transactionally. If required durable audit insertion fails, the mutation fails. Disclosure requires durable admission evidence; external telemetry failure is distinct. Bound denial-event queues and counters so attack traffic cannot exhaust audit storage. Preserve representative redacted denial events and aggregate overflow counts with explicit degraded health. Never permit a governed action merely because its audit path is unavailable.

## Browser and transport controls

Use explicit origin/CORS policy, secure HttpOnly cookie sessions where applicable, CSRF protection on cookie-authenticated mutations, session expiry and safe rendering of source/model text. Do not execute imported HTML or automatically navigate untrusted URLs. SSE reconnect reauthenticates and reauthorizes each emitted batch. MCP verifies issuer, expiry and intended audience/resource. A token valid elsewhere is not authority here.

Generic `source_ids` is required and must be a nonempty list of explicit IDs in the proposed v1 contract. Omitted or empty values fail validation, not an all-sources fallback. This is a documented proposed clarification of the PRD example. Node sources come from explicit authorized bindings. A future authorized-all selector requires a separate explicit contract.

## Verification and release

Use synthetic tenants, secrets and security events. Each negative test includes a valid positive control so universal denial cannot pass. Assert actual dispatch/network/log/persistence effects, not just safe response prose. Place deterministic barriers around revocation, rotation, cancellation, lease expiry and human decisions. Test the deployed database, connector and sandbox, not only mocks.

The 42 threat cases do not substitute for the required 1,000 isolation cases or the quality gates. Zero tested unauthorized disclosure is mandatory but does not promise zero vulnerabilities. All known critical/high findings must be resolved before release. RLM/graph/cache/stream features remain disabled until their enablement evidence passes; upstream internal caches still need authorization tests even when Raggard cache is disabled.

Scan exact locked Python/frontend/container/interpreter/model assets and preserve SBOM, licenses, notices and advisory/configuration mapping. Investigate reachable risk and upstream maintenance. No unsupported exception or security finding suppression is permitted. Development agent frameworks remain outside runtime dependencies.

## Incident and recovery policy

On suspected compromise, stop affected admission, revoke credentials/capabilities and preserve authorized redacted evidence. Follow the operator runbook for isolation and recovery under explicit operator authority. Do not publish private details or notify external parties automatically. A production security contact and disclosure channel must be assigned before release; none is invented here.

Restore remains network isolated until current identity/revocation state is reconciled, including events newer than the backup. Without authoritative reconciliation, affected reads remain unavailable. Expire stale sessions, leases, approvals and credentials. An RPO/RTO target never permits restoring revoked access.

Residual risks include already transmitted data, remote ACL observation lag, misleading authorized sources/model answers, upstream compromise, delayed provider billing, host privilege, shared-host timing/availability and unreplayable live sources. These require owner acceptance of deployment policy, not weaker isolation controls.
