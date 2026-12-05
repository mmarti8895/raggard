# Definition of done

## Phase 0 planning

Planning is ready for architecture review when the requested artifacts exist, every requirement has a source/test/task, the task graph is acyclic, naming-only PRD preservation passes, and an independent reviewer has examined the complete package. Proposed decisions and unexecuted gates remain explicit. Planning completion is not completion of all Phase 0 empirical gates.

The current planning checks are `python3 scripts/verify_planning.py` and `python3 scripts/verify_planning.py --self-test`. Evidence records the commands, exit codes, output and artifact hashes. No runtime behavior is inferred from these checks.

## Engineering task

Before work, a task has an ID, requirement references, explicit dependencies, owned paths, specialization, scope/non-goals, acceptance criteria, commands and expected evidence. All prerequisites must have accepted evidence. Implement a failing behavioral test first, then the smallest correct change. A changed interface requires contract validation and compatibility review. No task silently edits an approved requirement.

A task is complete only when its acceptance checks pass on the real implementation, targeted and relevant integration/regression checks pass, security/context isolation remains intact, independent review findings are resolved, and documentation/RTM/backlog are current. Preserve red/green outputs, commit or working-tree digest, exact dependency/environment versions and reviewer disposition. Do not weaken tests, suppress security findings or replace missing results with a narrative.

## CI and release gates

| Gate | Required evidence and failure behavior |
|---|---|
| Source and planning | Planning validator, current source/contract/RTM links, no unexplained requirement drift |
| Build/reproducibility | Frozen exact dependency locks and hashes; clean Linux/Python and frontend builds; image digests and provenance |
| Static quality | Formatter/lint/type checks and forbidden dependency-direction checks |
| Behavior | Unit, real-adapter contract, integration, security/adversarial and end-to-end suites for changed requirements |
| Isolation | Tenant RLS/composite-key tests, node/context/provider state tests, revocation races and shared-budget concurrency |
| Supply chain | Complete Python/frontend/container/model/interpreter SBOM, licenses/notices, secret scan, dependency/image scans and reachable-risk triage |
| Security | No unresolved critical/high finding at release. No unapproved exception or finding suppression. |
| Data changes | Migration forward/recovery evidence; restore and rollback procedures; retention/revocation preserved |
| Product quality | All applicable numeric evaluation gates and required UI/CLI/API parity; experimental features explicitly labeled |
| Operations | Compose/demo/runbook, health/readiness, redacted telemetry, quotas, RPO/RTO drill and operator recovery instructions |
| Release approval | Exact artifact digest, accepted reviews, signed/verified build evidence and explicit human publication/deployment authorization |

PR CI uses synthetic fixtures and no production credentials. Fork/untrusted contributions receive no write token or privileged secrets. Pin CI actions to reviewed commits. Separate untrusted builds from signing/publishing jobs. A failed prerequisite stops downstream release jobs. Use least-privilege short-lived identities and protected approval environments for publication.

Planned implementation commands include `uv sync --frozen`, `uv run ruff check .`, `uv run mypy src`, `uv run pytest tests/unit tests/contract tests/integration tests/security`, the acceptance commands in each task, UI lockfile install/build/smoke checks, and dependency/image scanners selected in the tooling task. They are not installed or passing today. The tooling task must make these commands exact and reproducible before dependent implementation proceeds.

Architecture approval never implies permission to push, merge, deploy or publish. Those remain explicit separate actions.
