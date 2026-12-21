# 0014 Parallel Phase 0 work

The owner authorized isolated local engineering and independent qualification on 20 December 2026. This records implementation scope. Formal release decisions still require the approver, timestamp and exact reviewed artifact digest.

## Decision

Retain [architecture approval](../phase0/execution/architecture-approval.json) and [local workspace limits](0013-local-workspace-evaluation.md). Use three tracks in the canonical graph.

- A. Local engineering can start at architecture approval. Derive local prerequisites from the P0 chain by replacing the implementation gate with the architecture gate for local work only. Keep technical prerequisites. RG-DEV-LOCAL can use the verified Nexus journey for session search and a separate disposable database for storage tests before the integrated service is ready.
- B. RG-EVAL-PLATFORM and RG-EVAL-RUNTIME can measure approved local subsets in parallel with RG-P0-DEPS. Candidate installation requires accepted inputs and isolation. Preserve the complete dependency review before final comparisons, scoring and adoption.
- C. RG-GATE-IMPLEMENT still needs all qualifications and explicit approval. Keep production dependencies and acceptance owners unchanged. Local results cannot authorize implementation in production, distribution, merge or deployment.

## Local interface amendment

On 20 December the owner explicitly approved the [mixed retrieval API and CLI](../../openspec/changes/archive/2026-12-20-rg-p0-mixed-retrieval/design.md) with separate operator grants. Keep the existing browser boundary. Use explicit agent IDs and a separate semantic opt-in. No browser credentials, model chat permissions, shared revocation service or production approval are implied.

## Disposable database profile for task 1.4

The approved integrated journey uses only synthetic, disposable Git and folder sources. Start the reviewed PostgreSQL and pgvector inputs in the existing private WSL lab. Keep socket trust inside the isolated mount, network and PID namespaces. Use the lab administrator only for setup and grant changes. Bind workspace and agent reads to separate non-owner logins, even when their file selections match. The operator grants each selection independently. A browser session cannot create an agent grant.

Keep ranking and live source checks in Nexus. Before disclosure, check the complete selected set against a single scoped SQL snapshot and the private Python evidence contract. Withdraw the two grants separately. Keep all rows on temporary memory-backed storage and require server cleanup and postflight verification. This profile cannot take personal files, enable interactive SQL or establish production authentication or retention. See the [integrated test](../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md).

## Consequences

A common production chain delayed independent local work. Simply opening the implementation gate would conflate evidence and permission. Instead check the local graph independently, keep release status separate and reverify any promoted implementation against accepted dependencies. Preserve read-only sources, current authorization, scope boundaries, private sessions, existing budgets and synthetic data for durable tests. No hosted calls, unreviewed workers, cache or recursive dispatch.
