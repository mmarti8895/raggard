# Phase 0 dependency execution evidence

Observed 2026-12-04 America/New_York / 2026-12-05 UTC. Task RG-P0-DEPS remains incomplete. The architecture approval permits empirical preparation; it does not approve dependency adoption or production implementation. [Approval record](../execution/architecture-approval.json), [current task state](../../../tasks/STATUS.md), [reproduction instructions](../../../evaluation/dependencies/README.md).

## Observed results

The second continuation adds [reviewed source and runtime evidence](../execution/resume-02/REPORT.md): all 71 selected wheels, a full installed candidate environment, real PostgreSQL namespace controls, and seven DSPy response-cache/serializer scenarios. The original results below remain historical evidence where explicitly labeled. Follow [current status](../../../tasks/STATUS.md) for unresolved acceptance gates.

| Check | Actual result | Evidence and limit |
|---|---|---|
| Python compatibility resolution | 71 exact packages resolved with hashes for Python 3.12 / Linux x86_64 | [Candidate lock](resolution/candidate.lock); resolution does not prove all packages run together |
| Exact-version advisory lookup | Corrected 71-version OSV query returned one advisory affecting DiskCache 5.6.3, represented by two alias IDs | [Request](resolution/osv-request.json), [response](resolution/osv-response.json); no image, native asset or model scan claim |
| LangGraph patch selection | Initial 3.1.1 store candidates rejected; candidates now PostgreSQL 3.1.3 and SQLite 3.1.2, checkpoint 4.3.2 | [Advisory](resolution/GHSA-6hmw-9432-67qq.json), initial and corrected locks retained |
| SQLite namespace regression | Old 3.1.1: 128 tests, 62 failures, exit 1. Fixed 3.1.2: 128 tests, no failures, exit 0 | [Evidence](store-tests/evidence.json), [red](store-tests/red-full.log), [green](store-tests/green-full.log); actual in-memory sync and async SQLite, no PostgreSQL claim |
| MCP intended-resource enforcement | Validation off: three failed subcases, exit 1. Validation on: all nine subcases pass, exit 0 | [Evidence](mcp-tests/evidence.json), [red](mcp-tests/red.log), [green](mcp-tests/green.log); SDK configuration proof, fixture verifier, no production identity/ACL claim |
| Installed environment consistency | Initial 38-package store and 28-package MCP checks passed; continuation installed the unchanged full 71-package candidate lock and passed `uv pip check` | [Full check](../execution/resume-02/candidate-pip-check.json); installed consistency does not prove all runtime combinations |
| Published artifact integrity | Initial 11-artifact inspection expanded to 71 selected wheels with matching hashes, identity, WHEEL metadata and RECORD | [Wheel inventory](wheel-artifacts/python-artifact-inventory.json); 86 embedded notice/license files collected, sqlite-vec embedded notices missing, native/vendored obligations unreviewed |
| PostgreSQL namespace regression | Adapter 3.1.1: 128 tests, 62 failures. Adapter 3.1.3: 128 passing tests; no errors/skips | [Evidence](postgres-tests/evidence.json); real PostgreSQL/libpq 16.15, single-connection stores, synthetic data; no RLS/pool/index qualification |
| DSPy response-cache and serializer behavior | All seven expected outcomes observed: two cache-active negative controls and five passing disabled-cache/serializer scenarios | [Evidence](dspy-cache/run-05/evidence.json); synthetic engines, no provider calls; unresolved DiskCache paths and OS containment remain gates |
| DSPy source correspondence | 275 package files match source; release workflow explains changed version metadata | [Comparison](dependencies/dspy-provenance-comparison.json); unsigned source tag, no found PyPI attestation, not a reproducible-build proof |
| Singer compatibility | Declared jsonschema 2.x conflicts with DSPy's >=4 constraint; wheel-only resolver rejects Singer 6.9.0 because no usable wheel exists | Static constraint conflict and resolver artifact failure are distinct; neither permits overriding requirements |
| Docker readiness | Docker 29.1.3 daemon responds, Compose 5.1.3 available; 12 CPUs and 16,034,983,936 bytes RAM reported | [Retained checks](readiness-checks.json); read-only observation, no image pulled or container started. Host does not meet the approved 32 GiB benchmark |

Direct current candidates are MCP 2.3.0, DSPy 3.5.0, LangGraph 1.2.25, FastAPI 0.165.1, Pydantic 2.14.4, psycopg 3.3.9, langgraph-checkpoint-postgres 3.1.3 and langgraph-checkpoint-sqlite 3.1.2. [Resolved inventory](resolution/resolved-inventory.json) holds metadata for every Python pin. It is a declared package inventory, not an installed SBOM or approved license ledger. Native libpq, container base layers, Deno/Pyodide/WASM packages and model assets need separate closure.

## Platform feasibility

[Primary platform report](platform/report.md) records immutable RAGFlow 1.0 and TrustGraph 2.8.17 source/image identities and compose dependencies. Registry manifest retrieval does not prove image contents, source correspondence, successful startup, ACLs or comparative performance. RAGFlow's Python source requires 3.13, so direct import into the 3.12 core is not currently compatible; an HTTP adapter remains a candidate.

[TrustGraph recovery](platform/trustgraph-recovery.md) resolved the historical configuration question: official historical templates for 2.8.17 exist. Later upstream templates explicitly mark 2.8 EOL. Current 2.11.9 is a replacement evaluation candidate with recorded exact source, template commit and flow image digest. It has not been deployed or adopted. Do not describe historical template retrieval as a human blocker. A frozen generated deployment and its full dependency/license closure still depend on the selected model configuration.

The approved benchmark requires 8 vCPU / 32 GiB Linux. This machine has 12 CPUs but about 14.93 GiB total RAM, with only about 3–4 GiB available when observed. A smaller smoke run cannot satisfy the reference benchmark. The owner confirmed OpenAI API access and a $0 evaluation cap and delegated host selection. The lead selected this host for development checks; gaming-PC specifications/access and exact no-cost model/embedding/runtime qualification remain unavailable. [Owner decisions](../execution/resume-02/owner-decisions.md) preserve added budget-UI and encryption directions. No provider calls or model spending occurred.

## Security and remaining gates

DiskCache 5.6.3 remains an unresolved finding; no fixed release is listed in the retrieved advisory. The original fixture adjacent to the [exact-wheel cache review](security/cache-review.md) was deferred. The continuation's separate [measured fixture](../../../evaluation/dependencies/dspy_cache/test_dspy_cache.py) now proves bounded response-cache behavior and serializer controls, but not every caller's non-reachability. Hostile cache files, class allowlists, scoped authorization and OS containment are still unqualified. No waiver or suppression is recorded. DSPy recursion remains disabled pending sandbox/runtime-asset, credential, egress, budget, cancellation and broker evidence. Graphiti's unauthenticated reference server remains unsuitable for direct untrusted ingress.

The [bounded maintenance review](dependencies/maintenance-review.md) uses 53 retained primary-source records. DiskCache's release/push gap, concentrated authorship and unanswered sampled reports create the strongest continuity concern. Active response in other projects does not prove every fix shipped: psycopg driver/pool and LangGraph async PostgreSQL reports remain exact-version runtime checks. The reported FastAPI logger mismatch concerns OpenTelemetry 1.46.0; source inspection of selected 1.46.1 supports the call signature, without claiming a runtime pass. No candidate was automatically upgraded on an issue report.

[Security review](security/review.md) is chronological: statements such as “none executed here” describe that review stage, followed by supplements. SQLite, MCP, PostgreSQL namespace and DSPy cache experiments close only their bounded upstream checks. They do not satisfy entire CORE-009/011/012, HUB-024 or Raggard isolation requirements. Broader PostgreSQL driver/pool/index behavior, complete transitive/native license approval, container SBOM/scans, runtime assets and model-license acceptance remain unperformed.

## Method and failures retained

Native specialists worked independently in separate temporary artifact directories; the lead alone integrated repository files. Dependency and platform specialists inspected primary sources, a security specialist challenged the findings and authored the MCP experiment, and a separate test specialist authored the SQLite fixture. The latter specialist's turn was interrupted by a content-risk filter; the lead inspected the synthetic fixture and completed it directly. An independent reviewer audits the integrated artifacts separately.

Initial command/setup failures were not treated as behavioral red: incompatible resolver flags, sandbox DNS/cache permissions, missing `httpx` import (installed SDK uses `httpx2`), SQLite transaction fixture setup, sandbox thread stall and duplicate unittest discovery. The SQLite connection was aligned with the upstream factory's autocommit mode; the duplicate class alias was removed. Final red and green runs used the same corrected assertions. Earlier diagnostic logs remain separate from the final 128-test evidence.

The original approved planning manifest remains unchanged. Current execution evidence is recorded separately. Neither Git's empty tracked diff nor static metadata is used as proof of application completion; the initial repository held most project artifacts as untracked files.

## Independent closure

The [fresh independent review](../execution/independent-review.md) resolved both findings after correction and reruns, with no new blocking review defect. It independently reproduced MCP controls and the revised synchronous SQLite controls, checked refreshed full-suite hashes, all 53 maintenance evidence hashes and planning mutations. It did not independently reinstall dependencies or rerun async tests; full async execution remains lead evidence. [Planning regression output](../execution/planning-regression.json) records structural checks only. Phase 0 and dependency acceptance remain incomplete.
