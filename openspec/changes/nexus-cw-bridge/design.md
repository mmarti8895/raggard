## Context

Static Nexus uses a restrictive content policy. Its bearer-protected agent HTTP server rejects browser Origin headers. A browser cannot safely reuse that endpoint.

## Goals / Non-Goals

Connect an opt-in local workspace to the engine in an isolated single-operator evaluation. Keep the existing static launcher, CSP and agent HTTP behavior unchanged. No permissive CORS, external bind, browser bearer, arbitrary path, provider URL or automatic grant discovery. Closing the session revokes access.

## Decisions

Specify and test a separate opt-in loopback entry point that serves its own UI and same-origin requests. Reuse the query engine server-side on a preapproved indexed fixture. Bind access to an expiring workspace session with request forgery protection, exact Host and Origin validation and server-owned grants. Enforce policy independently of the UI. Bound requests, cancel work and keep credentials outside browser scripts. Document any approved API in OpenAPI.

## Dependencies and approval

Require accepted evidence from [privacy](../archive/2026-12-19-nexus-cw-privacy/tasks.md). Obtain explicit approval for the separate local interface, session and authorization design before adding routes or changing contracts. The owner approved this single-catalog loopback design on 2026-12-19. OpenSpec readiness reports artifact availability only.

## Risks and verification

Start all three surfaces independently. Exercise an approved browser query, session expiry and a live policy change before delivery. Confirm agent parity and the static UI still works with the new launcher stopped. Record same-origin request to checked citation using the [shared review procedure](../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
