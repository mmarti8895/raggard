# RG-P0-PG-DISPOSITIONS-30

OpenSpec rg-p0-deps 3.3 remains open. This offline review covers CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08. It uses the [WSL-29 profile](../postgres-wsl-29/REPORT.md) and the [outstanding obligations](../postgres-asyncflat-21/remaining-obligations.json). The [map](map.json) classifies the selected versions only. No application configuration, dependency selection or acceptance criteria changed.

## Driver and pool

The [13 observations](../postgres-wsl-29/driver.json) include four failures. The following constraints apply to any future adapter proposal based on this evidence.

| Finding | Tested control and limits |
| --- | --- |
| Empty and failing SQL with prepare_threshold=0 | At 0, 10 and 20 iterations each accumulated 0, 10 and 20 server statements. Use prepare_threshold=None for these paths. Both controls stayed at zero. Valid SQL at threshold zero reached one and stayed there, confirming catalog visibility. |
| Marker persisted across normal pool return without reset | Require reset on return. The marker cleared on the same backend after normal return, error and cancellation. This alone cannot establish tenant isolation. |
| Unclosed stalled connection timed out | Require explicit bounded pool close on failure. The managed control propagated the error. Keep the supervisor deadline. |
| Queued and active cancellations | Both reused the same backend with no pending tasks. Preserve both regression cases. |

## Index lifecycle

[Direct results](../postgres-wsl-29/index.json) and [case summaries](../postgres-wsl-29/runs.json) support three direct paths in this fixture only. Sync flat, sync HNSW and async HNSW passed. Exclude direct async flat from passing paths on 3.1.3. Async setup raises `Invalid index_type for pgvector: flat` at aio.py:285. The [pinned source review](../postgres-asyncflat-21/selected-source-review.md) identifies the missing migration condition check. [Upstream issue 10015](https://github.com/langchain-ai/langgraph/issues/10015) corroborates the symptom on another version.

Synchronous setup followed by connection close, a new async connection, three writes, search and close passed separately. Upstream support remains unverified. Keep this lifecycle experimental. Do not count it as a fourth direct pass, patch vendor code or manufacture a migration row. A future fix requires a separately reviewed selection and a fresh direct regression.

## Remaining evidence

- 3.3 retains row-level authorization, authentication, encrypted transport and checkpoint recovery. The [namespace matrix](../postgres-wsl-29/namespace.json) exercises store operations. It cannot demonstrate these properties. Define bounded fixtures before execution and retain the current private socket restrictions.
- 3.4 retains framework and shared checkpoint version compatibility. 4.2 retains export and replay against a replacement. 6.1 requires independent review across the complete selection.
- No live rerun. The [offline regression](../../../../evaluation/dependencies/postgres_controls/test_dispositions.py) compares normalized receipt hashes to the run ledger and both executed script hashes to the staged profile. Index case details are retained summaries. The test does not rederive individual raw case hashes.

## Verification

`uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile` passed seven tests. Coverage of test_dispositions.py was 71 statements and 14 branches with zero misses. Ruff lint and format checks passed. Independent review identified overlapping classifications and incomplete handoff validation. After correction, in-memory checks rejected a truncated lifecycle, changed driver pin, overlapping direct and experimental cases, duplicate reset control and substituted experimental case.
