# RG-P0-DEPS published-artifact verification

Retrieved 2026-12-05 UTC (2026-12-04 America/New_York). Read-only source inspection; no third-party package was installed or imported. Repository files and global configuration were not changed. This is partial task evidence, not adoption approval or a complete dependency security review.

## Candidate set

The smallest direct set among the requested candidates with mutually compatible declared Python/package ranges is:

- REST/schema: fastapi==0.165.1, pydantic==2.14.4.
- Protocol: mcp==2.3.0.
- Driver: psycopg==3.3.9, with system libpq still separately required for the plain distribution.
- Gated reasoner experiment: dspy==3.5.0, no provider, Deno, or development extras selected here.
- Workflow experiment: langgraph==1.2.25 plus langgraph-checkpoint-postgres==3.1.3. Include langgraph-checkpoint-sqlite==3.1.2 only for the SQLite comparison; it is not necessary to add both backends to production.

Each exact release exists on PyPI with a non-yanked py3-none-any wheel. FastAPI declares Python>=3.11; DSPy>=3.10,<3.16; other requested packages>=3.10. These declarations permit Python 3.12. They do not prove a resolver solution or runtime behavior. LangGraph and both corrected stores require langgraph-checkpoint>=4.3.0,<5.0.0. LangGraph requires SDK>=0.4.6,<0.5.0. Pydantic requires native pydantic-core==2.50.5. MCP additionally brings mcp-types==2.3.0 and httpx2>=2.10.0; FastAPI requires Starlette>=1.6.0. Native/platform and transitive closure belongs to the lead's resolver evidence.

Primary package metadata endpoints are recorded per package in artifact-evidence.json, for example https://pypi.org/pypi/mcp/2.3.0/json. Exact wheel URLs, published SHA256 values, independently computed hashes, upload timestamps, Requires-Python/Requires-Dist, and full included license text are retained there. Ten wheels plus the DSPy source distribution were downloaded; all eleven hashes match PyPI. Included direct licenses are MIT except psycopg LGPL-3.0-only. DSPy also bundles lm15 MIT and LiteLLM-derived model metadata license/provenance files; the latter license excludes enterprise content, and the inspected model_metadata directory contains only LICENSE, __init__.py, provenance.json, and snapshot.json.gz. No complete transitive/model/image license acceptance follows.

## Corrections and advisory constraints

The prior 3.1.1 checkpoint floor is insufficient. https://github.com/advisories/GHSA-6hmw-9432-67qq identifies namespace labels containing '.' crossing namespace boundaries and fixes PostgreSQL in 3.1.3 and SQLite in 3.1.2. The earlier https://github.com/advisories/GHSA-47pj-3jcm-6whg prefix/wildcard issue is fixed in 3.1.1. Test both classes, including sibling prefixes, dots, wildcard characters, and case boundaries; namespaces do not replace authorization.

MCP 2.3.0 is outside published affected version ranges retrieved from the twelve-entry upstream advisory list. However https://github.com/advisories/GHSA-w4fh-qvv9-3v23 explicitly states an upgrade alone does not enable audience checking. Configure validate_token_resource=True and resource_server_url and return AccessToken.resource, or enforce audience in the verifier; include wrong-audience tests. SDK setup remains an open behavioral gate.

FastAPI 0.165.1 exceeds the fixed 0.163.2 floor for high-severity request-parameter quadratic processing: https://github.com/fastapi/fastapi/security/advisories/GHSA-f56c-v883-vx8r. LangGraph 1.2.25's SDK and checkpoint lower bounds exclude the retrieved SDK authorization/URL-path and checkpoint-deserialization affected ranges. Full lists from MCP, LangGraph, FastAPI, Pydantic, DSPy and psycopg are retained as *-advisories.json. Empty DSPy/psycopg lists are not vulnerability-free findings. Pydantic's old infinity advisory contains an unhelpfully broad 'all' range and old v1 patched versions; do not turn that literal source field into an automated clean/affected conclusion without package-version advisory normalization. A current resolved-graph scanner remains necessary.

## DSPy provenance

The 3.5.0 tag resolves through annotated tag c1c498fae08a331fd2057c1d68869d7ca2f94056 to commit 4e9db7a83e71e4c36315a2402ae7ffd0c6493404. The tag is unsigned. Compare the release workflow at https://github.com/stanfordnlp/dspy/blob/4e9db7a83e71e4c36315a2402ae7ffd0c6493404/.github/workflows/build_and_release.yml: it explicitly rewrites pyproject.toml and dspy/__metadata__.py to the tag version before building.

Downloaded sdist pyproject differs from tagged source only by 3.4.1→3.5.0. The wheel contains 275 byte-identical package files relative to the commit archive and one altered __metadata__.py with only that same version substitution. No wheel-only package files exist. Two source-only files are an editor workspace and datasets/alfworld/base_config.yml. This explains the earlier version discrepancy, with all compared runtime source files unchanged. The missing optional dataset config still warrants a fixture if that dataset feature is used.

The PyPI provenance endpoint https://pypi.org/integrity/dspy/3.5.0/dspy-3.5.0-py3-none-any.whl/provenance returned 404; the workflow explicitly sets attestations:false. Byte comparison is supporting provenance evidence, not a verified publisher/source attestation or a reproducible build. Detailed comparison is in dspy-provenance-comparison.json.

## Exact operations and results

Initial sandbox command `curl -I --max-time 20 https://pypi.org/pypi/mcp/2.3.0/json` failed exit 6 (DNS); the approved escalated retry returned HTTP 200, exit 0. Public retrievals then used `curl -fsSL --max-time 30 URL -o LOCAL_PATH` (45 seconds for source/wheel downloads), exit 0 for retained metadata/advisory/wheel/archive files. The guessed `.github/workflows/pypi_release.yml` URL returned 404/exit 22; tree discovery identified build_and_release.yml, retrieved successfully. The DSPy provenance URL returned 404/exit 22 as above.

`python3 /tmp/raggard-execution/dependencies/inspect_artifacts.py` exited 0, checking 10 package versions, 11 downloaded artifacts, 0 hash failures, 0 wheel identity failures. It only uses the standard library to inspect zip/tar metadata; it does not extract or execute upstream files. The exact script is retained. DSPy comparison likewise used zipfile/tarfile/difflib on bytes, with the complete output retained in dspy-provenance-comparison.json. Artifact presence and metadata assertions are verification results, not product tests.

## Adopt versus build

Reuse the HTTP, validation, MCP, and SQL components behind narrow adapters after unresolved gates pass. The scoped authorization/evidence/budget semantics remain Raggard-owned. Evaluate LangGraph persistence and DSPy reasoning as optional adapters; adopting their public object formats would increase replacement costs, particularly for live checkpoints and serialized DSPy objects. Do not write a custom dependency resolver or approval engine: compose uv resolution/export, pip-audit JSON/CycloneDX and existing artifact metadata. A small standard-library evidence collector can retain exact commands, source URLs, hashes, licenses and unresolved statuses without pretending those outputs establish approval.

Open: full resolved graph/advisory and license closure; system libpq or binary bundle choice; runtime/model/interpreter/image assets; denied-path and isolation behavior; issue response and maintainer-risk census; artifact attestations; production adoption/license approval. The already-recorded maintenance activity in the research document was not independently remeasured by this artifact-focused subtask. RG-P0-DEPS remains incomplete until these gates are resolved or explicitly retained as blocking.
