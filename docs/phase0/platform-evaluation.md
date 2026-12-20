# Platform and runtime evaluation protocol

Status: full comparison pending. See [local retrieval](platform-results/README.md) and [paired workflow evidence](runtime-results/REPORT.md). Requirement references: core section 5.1, FR-15, GOV-02 and companion section 10. No candidate has a measured score.

## Decision and experiment

Compare RAGFlow, TrustGraph and a thin PostgreSQL/DSPy contender before production implementation. Evaluate each as a whole platform and as a restricted ingestion/retrieval adapter. Use one synthetic source snapshot, ACL matrix, query set, model/embedding configuration and total request budget. Record exact artifact digests, all service dependencies, CPU/RAM/SSD allocation, cold/warm state and provider pricing. Do not reuse an already indexed corpus for one candidate while timing ingestion for another.

The lab is disposable and contains synthetic credentials only. It is isolated from production networks and developer secrets. Dependency/image/license checks precede installation of a selected artifact. Service startup is explicit task scope, never an incidental documentation command. No platform is installed by this planning run.

## Mandatory gates

1. Zero known ACL bypasses across direct APIs, ranking, caches, graph paths, recursive tools and result display.
2. Source citations resolve immutable source/version/locator/hash through current authorization.
3. Read-only typed tool broker covers every root/nested/retry/provider path.
4. Canonical metadata and evidence can be exported and reconstructed without provider-specific IDs.
5. Exact artifact, transitive/model/image licenses and intended distribution are accepted.

Failing a hard gate disqualifies that integration mode regardless of weighted score. Unknown is not pass. A backend with no per-source authorization may be considered only for a demonstrably isolated authorized dataset, with tests proving no cross-scope scoring or disclosure. Post-ranking filtering fails FR-04.

## Weighted score

Score each dimension from 0 to 100 using retained measurements and a frozen rubric before running the held-out set. Weighted total is `0.30*quality + 0.25*evidence_acl + 0.15*operations + 0.15*portability + 0.15*latency_cost`.

| Dimension | Measurement and rubric |
|---|---|
| Quality, 30% | 50% grounded answer accuracy and 50% recall@20, each measured as percentage on identical labels. Report per-category failures even if average passes. |
| Evidence/ACL, 25% | 50% locator correctness and 50% human claim-support precision. ACL disclosure remains an independent hard fail, not an averaged metric. |
| Operations, 15% | Four equally weighted documented checks: single-node resource fit, clean reproducible deployment, crash recovery, timed restore. Each scores 0 for failed/unknown, 50 for partial/manual with documented limitations, 100 for reproducible pass. |
| Portability, 15% | Four equally weighted checks: source/ACL export, evidence/version export, node/workflow configuration mapping, restore to a second adapter. Same 0/50/100 rubric. |
| Latency/cost, 15% | 50% latency and 50% cost. Score100 when all applicable PRD targets pass, 50 when within2x target with explicit partial behavior, 0 when worse/unknown. All raw median/p95 metrics retained. |

This rubric operationalizes the PRD weights and is proposed for approval before evaluation. If RAGFlow passes all hard gates and scores >=80, reuse ingestion/retrieval. If full routing, recursive execution, memory and evidence contracts also pass, adopt wholesale. Otherwise record the failing requirements and select the least complex passing integration. Compare TrustGraph on the same rules, without inventing a second undocumented automatic adoption threshold.

## Runtime comparison

Compare the narrow PostgreSQL DAG with LangGraph library plus an exact checkpoint adapter. Run identical typed joins, parallel branches, durable human interrupt, duplicate resume, stale proposal, source revocation during wait, rollback, cancellation, ambiguous provider outcome and lost-lease fixtures. Measure operation count, dependencies, state migration/export and recovery behavior. `graphlib` supplies topology validation only; it does not prove durable execution.

For DSPy, demonstrate interception of root prediction, sub-LM, batch, sandbox-created modules, retries, fallback and streaming. Inject an unauthorized tool, unknown paid price, exhausted parent budget and cancellation. Count actual dispatched calls independently of DSPy callbacks. Inspect interpreter reset and provider caches across tenants and nodes. Keep recursive mode disabled if any path bypasses admission or isolation.

## Evidence package and commands

Future lab entry point is planned as `uv run python -m evaluation.platform_bakeoff --manifest eval/manifests/platforms.json`. It does not exist yet. Its task must first implement a fixture-only driver with contract tests. Runtime comparison is planned as `uv run pytest tests/evaluation/test_runtime_comparison.py`. Use the isolated workflow recipe linked above for the paired comparison. Ordinary test discovery skips the isolated candidate. Neither planned command establishes full qualification.

Retain environment/lock/image digests, corpus/label hashes, normalized run records, resource samples, security/export results, confidence intervals, score calculations and adopter/reviewer sign-off. A report missing any hard-gate result is incomplete. No production implementation task is ready until the decision task is accepted.
