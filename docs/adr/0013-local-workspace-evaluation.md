# 0013 Separate local workspace evaluation from production acceptance

Proposed 19 December 2026. This record grants no new execution or release authority.

## Problem

At 7b048eb, all eight RG-CW tasks inherit RG-P0-RELEASE through RG-CW-REVIEW. Review also requires RG-P0-UI and RG-P0-EVALUATION. Those checks cover production nodes, connectors, templates and recursion. None is needed to test a README in the existing static browser. Production packing also depends on full source ingestion, and production retrieval waits for the model budget. Isolated fixtures can exercise both earlier.

## Decision

Add ten RG-EVAL-CW component tasks to the existing evaluation phase, with a separate [OpenSpec change per task](../requirements/context-workspace/ROADMAP.md). Reuse the recorded architecture decision as the common prerequisite. Keep the P1 priority and the 50 earlier records intact. No production task takes a dependency on a local result.

| Local work | Prerequisite that can wait | Evidence needed instead |
|---|---|---|
| Browser import and privacy | Production UI, authority service and release | Static loopback UI, synthetic inputs, storage bounds and stale-result tests |
| Compact evidence and relevance | Full ingestion, production routing, live model | Pinned, authorized fixtures and existing query engine |
| Turn preview | Model installation | Verified packing and clearly identified fixture counters |
| Connected search | Production database and all six connectors | Verified local policy, approved session boundary and scoped operator grant |
| Git and folder search | Generator availability | Connected search and approved bounded ingestion |
| Local model check | Complete catalog ingestion | Connected boundary and approved offline generator |
| Single-file chat | Multi-store onboarding and durable memory | Import, local model, retrieval, budget and their prerequisites |
| Integrated session | Hosted providers and publication | Verified chat and both local source types |

## Invariants

The [architecture decision](../phase0/execution/architecture-approval.json) preserves empirical dependency, platform and runtime qualification and human implementation approval. Keep the existing production UI, evaluation, security regression, acceptance and release gates. Full workspace verification stays with RG-CW owners after release readiness. Re-run production tests against production artifacts. A local pass provides no credit toward those gates.

Keep static Nexus offline. Keep agent HTTP bearer and browser-origin restrictions intact. Require separate review of any connected interface, new dependencies, persistent shapes, credentials and transfers. Fail closed when authorization is missing. No automatic download, hosted call, production data, source writes, streaming, deployment or publication. Operator decisions on hosted access, OAuth and remote sources remain with the full requirements.

## Alternatives and recovery

Deleting the release edge leaves other production dependencies in place and changes the full acceptance rules. Reclassifying the original tasks as evaluation would remove their production gate checks. A second independent production implementation would duplicate the engine. Instead, extend the existing local evaluation and keep each change reversible. If a prerequisite fails, reopen dependent local evidence and continue unrelated work. The offline launcher remains available.
