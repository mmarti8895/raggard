# Evaluation and comparative RAG strategy

Status: full evaluation pending. The [local retrieval baseline](platform-results/README.md) has separate development measurements. Requirements: core section 11, FR-15, GOV-02 and companion section 11.

## Corpora and labels

Use at least 200 labeled core queries across exact identifiers, paraphrases, multi-hop reasoning, code, SQL, temporal changes, unanswerable questions and adversarial prompts. Include source revisions, deletions, conflicting facts and per-principal ACLs. Each case specifies authorized sources, expected evidence/answer or denial, time assumptions and budget. Keep tuning and held-out test sets disjoint by source/question family to reduce leakage. Freeze splits before optimization.

Use at least 50 labeled cases for each of the five templates, including missing/conflicting data and human escalation. Two reviewers label a representative claim/evidence sample and adjudicate disagreement. Record label provenance and rubric versions. Model judges are supplementary and cannot replace human support labels or deterministic SQL/report totals.

Use synthetic tenants, credentials, events and adversarial payloads. A fixture manifest includes license, source provenance, seed, content hashes, snapshots, expected policies and parser versions. Do not put real security events or secrets into the repository.

## Baselines and fairness

Mandatory comparisons are fixed top-k vector RAG, lexical, hybrid RRF, agent+hybrid and RLM+hybrid; graph is an optional separately labeled arm. Nodes compare against generic Raggard and fixed RAG. Use identical source snapshots, permissions, model/provider, embedding configuration and aggregate token/tool/time/cost caps. Tune each baseline only on the tuning split and disclose parameter budgets. PostgreSQL full-text ranking is not BM25. Evaluate an actual BM25 implementation only if lexical recall misses the target.

Reference hardware is Linux, 8 vCPU, 32 GiB RAM and SSD. Run 100k normalized spans at ten concurrent simple queries. Report 1M-span scaling separately. Record external model/embedding service latency and connector latency separately. Run cold and warm conditions with explicit cache policy. Do not allow an unauthorized warm cache to improve a candidate's score.

## Unchanged release targets

| Metric | Gate |
|---|---|
| Hybrid recall@20 | >=85% |
| Grounded answer accuracy | >=80% overall; simple-task regression no more than5 percentage points versus hybrid |
| Complex answer gain | >=10 percentage points over fixed top-k vector RAG, otherwise RLM remains experimental |
| Citation locator correctness | >=99%, zero fabricated IDs in the test suite |
| Human claim support precision | >=95% |
| Unauthorized disclosure/dispatch | Zero in tested adversarial cases, no claim of zero vulnerabilities |
| Retrieval latency | p95<=2s excluding generation |
| Complete simple answer | p95<=10s at stated load/model |
| Complex answer | p95<=60s or explicit partial result, bounded retries |
| Cost | Median/p95 and quality per dollar; complex target<=2x hybrid |
| Local freshness | p95<=60s under normal load; scheduled sources evaluated against cadence |
| Revocation | Next operation/cache read/handoff/display rejects revoked access |
| Setup usability | Median<=5min excluding consent/backfill; at least18 of20 representative tasks without code |
| Node publish/rollback | Visible<=5s without restart |
| Context compilation | p95<=200ms excluding retrieval/model |
| Catalog | p95<=500ms |
| Isolation | At least1,000 cases, zero irrelevant-node instructions/unauthorized data; deterministic generic route/evidence/envelope hashes unchanged |
| Typed outputs | >=99% after bounded repair; invalid payloads never downstream |
| Template quality | At least50 labeled cases per template; adjudication macro-F1>=0.85 with class precision/recall/escalation coverage |
| Reporting | Counts exactly equal deterministic authorized fixture aggregates |
| Specialized gain | >=10 percentage points on selected held-out specialized benchmark, otherwise revise templates or keep experimental |
| Recovery | RPO<=24h and RTO<=4h in timed drills |

Confidence intervals use paired bootstrap by query/source family for comparative accuracy and cost, and Wilson intervals for binary proportions. Retain raw samples and seeds. Latency reports specify warmup, sample count, concurrency and timeout treatment; timed-out calls count as failures/partials rather than disappearing from p95. Include all categories and worst-case failures. A quality gain does not compensate for a security failure.

## Release interpretation

All P0 behavior and security gates must pass for a combined P0 release. An experimental performance label does not waive tenant isolation, output validity or mandatory connector/UI behavior. RLM can remain disabled/experimental under the PRD fallback; the release manifest must state it. Unsupported P1/P2 features remain absent or disabled in discovery. No superiority claim is permitted before the comparison passes and reviewers approve the evidence.

Future commands are `uv run raggard eval --manifest eval/manifests/core.json`, `uv run raggard eval --manifest eval/manifests/templates.json`, and targeted acceptance tests listed in the RTM. The CLI and fixtures are future backlog work. This planning run validates the coverage and gates, not their runtime results.
