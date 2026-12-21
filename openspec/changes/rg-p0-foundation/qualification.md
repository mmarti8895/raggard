# Local v1 qualification

December 21 follow-up at `c572aed`. The [clean Windows and Linux runs](../../../docs/phase0/VERIFICATION_MATRIX.md#clean-build-replay) installed the same wheel in fresh qualification environments and ran the component and contract suites from the installed package. Both accepted a four-call budget and denied 31. The hosted review, full service prerequisites and exact production inputs remain unresolved for task 1.3.

## Local token and budget boundaries

December 21, 2026. Task 1.3 after 2.1 through 2.3. At `7b3c445` the fixed clock allowed a fractional future start time, a boolean and a numeric string. Six CLI cases accepted increases across query, node and workflow requests. At `b16831a` optional `nbf` must be an integer as required by the local time policy. A token starting at the current second succeeds. The stdin validator applies the existing trusted default ceilings before reporting success. No schema or grant changed.

The [integrated verification](../../../docs/phase0/execution/security-checkpoint.md) includes the [real MCP fixture](../../../docs/phase0/execution/mcp-sessions/times.md) and matching locked builds. The Windows and WSL Linux wheel SHA-256 is `3e732fa89f53700f01ef6af865dfa5a6a51a8a52bbd9b9b196a572b4edb1cad9`. Preserve the reviewed build input and hosted CI requirements.

## December 20 baseline

20 December 2026. [ADR 0015](../../../docs/adr/0015-phase-zero-qualification.md) extends the private component under [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md). See [contracts](../../../docs/contracts/README.md) and [the execution register](../../../docs/phase0/execution/parallel-tracks.md) for the parent requirements.

## Reproduce

Use uv 0.11.2 in a clean checkout. Set RUNNER_TEMP to a fresh private directory for local Bash runs. These are the [CI commands](../../../.github/workflows/foundation.yml). They use synthetic inputs. The first sync requires access to the pinned packages.

~~~sh
uv lock --check
uv sync --frozen --extra qualification --python 3.12.10
uv run --no-sync ruff check src tests/components tests/contracts
uv run --no-sync ruff format --check src tests/components tests/contracts
uv run --no-sync mypy src tests/components tests/contracts
uv run --no-sync python -m raggard.contracts.export --check
uv run --no-sync coverage run --branch --source=raggard -m pytest -q
uv run --no-sync coverage report -m --fail-under=100
uv pip check
uv build --offline --no-cache --wheel --out-dir "$RUNNER_TEMP/wheels"
sha256sum pyproject.toml uv.lock .venv/bin/python "$(command -v uv)" "$RUNNER_TEMP"/wheels/*.whl
~~~

- At 1fcf8b2 the previously absent build and lock became executable. The [lock](../../../uv.lock) has LF SHA-256 `973d7949d3a485dd800ad04eefee3e2bd99aac2aafd7058681ae99970dbe4c9f`. GitHub PR checks have a read-only token, no persisted checkout credential, no deployment step and a 12-minute timeout. Checkout is commit pinned. The Linux uv wheel is hash pinned.
- At 3487f45 [issuer verification](../../../src/raggard/v1/issuer.py) checks a signed API access token against operator-supplied public keys, one issuer, one audience, a one-hour maximum lifetime, a subject and client mapping, and both granted and requested scope. The tests use ephemeral keys, synthetic subjects and a fixed clock. Replacing the key set rejects retired keys. The 21 cases include changed mappings, expiry and an ID-token-shaped input. No live identity provider, interactive login, browser grant, automated key discovery or production authority is asserted.
- At 48fc8ad the final commands above passed on Windows and in a fresh Ubuntu 24.04 WSL temporary directory under UID 65534. Both used CPython 3.12.10. All 79 tests and 41 subtests passed. The 691 source statements and 130 branches had no misses. Including tests on Windows gave 1,337 statements and 224 branches at 100%. Ruff lint and format and mypy passed on 20 files. The independent local Linux run exercised the workflow commands. No hosted CI run took place.
- The Linux staging run initially missed both development fixtures. The repaired run copied the two PRDs, locked project files, contracts, source, both test directories, `eval/manifests/development.json` and `docs/phase0/platform-results/development.json`. CI now watches the fixtures. Preserve Git source mode 0644 and LF on both systems. Initial worktree line endings and inherited mount modes differed. Two Windows builds and the final Linux build produced wheel SHA-256 `4f416997c2af7d6531578b93251e229e3bdb55dd26d6be2e500b6cef19bff9c3`.
- A separate offline install could not resolve cached Windows wheels. Exporting the frozen qualification group with hashes and installing only wheels in a fresh Python 3.12.10 environment worked. `uv pip check` passed for all ten installed distributions. The packaged CLI accepted a valid query with exit 0. A caller-supplied tenant produced exit 2 and a generic error.

## Contract evidence

The [operation registry](../../../src/raggard/v1/operations.py) describes 47 candidate HTTP operations across 41 paths. [Four request adapters](../../../src/raggard/v1/interfaces.py) produce the same typed input for each of ten proposed MCP tools. Administration and human decisions stay outside the model tool list. P1 history is absent. The tests compare generated artifacts, check Draft 2020-12 schemas, validate both PRD examples and cover invalid requests, reduction-only limits, missing revisions, missing keys and disclosure metadata. A prepared request can reuse its key across retries. The compiler never submits a request, creates a receipt or grants authority.

The route matrix also verifies all 47 HTTP inputs against Python and CLI normalization. The first pass rejected a valid string page limit. Strict decimal conversion at the HTTP boundary fixed it. All 19 GET routes were checked against an independent list. CLI-only commands validate artifact references and tuning inputs without starting work. Ingestion maps to bounded sync. Reauthentication accepts only a credential reference and requires a revision. A review reproduced mutation of a validated credential update and the added regression now requires a frozen record. In a disposable Linux copy, replacing /v1/query with /v1/drift in OpenAPI failed the artifact comparison as expected.

Initial tests failed on absent records, adapters, artifacts and CLI. Independent reviewers identified a rejected dotted node ID, missing node result pins, overly permissive map keys and an ignored null key on read. Regressions now cover each case. A second review found a Python JSON Schema validator accepting a trailing newline in an identifier. Both malformed keys and source IDs reproduced that disagreement. The explicit line and property-name constraints now reject them.

Pydantic 2.14.4 generates bounded data shapes. PyJWT 2.15.1 and cryptography 51.0.1 check signatures. These match [evaluation versions](../../../evaluation/dependencies/postgres.lock). Their optional qualification group keeps the private runtime independent. The issuer uses the [JWT access token profile](https://www.rfc-editor.org/rfc/rfc9068.html#section-4) and operator-pinned RS256 keys. The qualification models use Pydantic internally. Existing private contracts remain standard-library records. The frozen development set is separate from the production dependency acceptance record.

## Limits

Task 1.3 remains open for acceptance of the exact build inputs and a CI result on the reviewed revision. The frozen local build is a candidate. No remote PR was submitted. Downstream transport and UI integration are separate from component acceptance. End-to-end service parity, scope-bound pagination, per-node input and output schemas, durable acceptance, cancellation, live issuer lifecycle and all adapter integrations still require their approved backends. The current contract uses a bounded scalar field map for node payloads and reviewed artifact references for drafts. The existing Nexus endpoints continue to serve their own evaluation profile. No new API is listening. No production lock, hosted CI result, release approval or downstream task completion follows from this run.

## Reviewed local build and immutability

December 20, 2026. Code e6bdfe4, task 1.3 under ADR 0015 after 2.1 through 2.3. Requirements and limits follow the [foundation register](../../../docs/phase0/execution/parallel-tracks.md). No public wire change.

On d503976 the [first seven regressions](../../../tests/components/test_immutable_maps.py) reported missing TypeError or ValueError. Clearing a prepared one-call budget restored the 30-call default under the same key. SQL accepted two rows for a one-row calculation. The first repair blocked direct updates but independent review reproduced a changed budget during equality comparison and a leaked field in a masked dump. Another test reproduced rejection of a reused validated budget.

The final records store scalar pairs in immutable tuples and delegate filtering to the Pydantic serializer. Validated budgets work in subsequent requests, including default budgets. Sequence pairs still fail validation. The checks cover SQL parameters, result rows, aliases, workflow inputs, copies, exclusions and declared row bounds. Revert the candidate locally by withholding the v1 adapter. Preserve the separate Nexus grants.

The CI job previously built with the default cache and omitted build identities from its output. It now checks compatibility of installed packages and builds offline without cache through the pinned uv tool's built-in backend. The frozen sync is a separate stage. No new build package was resolved during the offline build. The hash report is evidence for review, not an approved allowlist.

| Input or result | SHA-256 |
|---|---|
| pyproject.toml | `5c1798da49cc754aaf00237f8b871dbc731ec81881d2adaf70d677eba17debef` |
| uv.lock | `973d7949d3a485dd800ad04eefee3e2bd99aac2aafd7058681ae99970dbe4c9f` |
| Windows venv python.exe launcher | `0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14` |
| Windows uv 0.11.2 | `0548e585d7030d3be5e23cbf32da0d510a4225d15b72c28b15cc7ee7187dbb59` |
| Linux CPython 3.12.10 executable | `bb51835a056505237a67178912a78185ce18a378d65cc3a97f2bc1ed1629010c` |
| Linux uv 0.11.2 executable in CI-pinned wheel | `5c339318bf969cb34848d7616a0c9e6ab27478a8b5cb46dd3ae94d182ea5aa8d` |
| Both raggard-0.1.0.dev0-py3-none-any.whl builds | `df7eb01df937e7f3018ca49b656d5e3e62ad7736ce597ea018aeed82c36cd444` |

The Windows 3.12.10 environment and a fresh unprivileged Linux checkout copy under Ubuntu 24.04 WSL passed 89 tests and 41 subtests each. Linux covered 713 source statements and 132 branches. The Windows run with `--source=raggard,tests/components,tests/contracts` covered 1,419 statements and 230 branches. Both measured 100%. Ruff lint and format, mypy, schema export and lock checks passed. The Linux frozen sync used 25 distributions and Windows pip check covered 26. The Linux run verified the exact embedded uv executable against its CI-pinned wheel and exercised the final job commands locally. Windows used Get-FileHash for the same checks.

The packaged Python files matched the checkout. Executing the CLI from the wheel with isolated Python accepted a synthetic query and rejected caller tenant and paid-budget fields with exit 2. No input marker was echoed. The local Raggard menu help remained available. No interface was activated. Live identity, full service parity, accepted build inputs and a successful hosted run on the reviewed revision remain open.

## Integrated checkpoint

The lead reran `python3.12.exe -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch evaluation.labels.test_corpus` and the discovery command `python3.12.exe -B -m unittest discover -s evaluation/dependencies/<suite>` separately for distribution, recovery and layers. All 32 tests passed. Ruff lint and format passed for the seven affected evaluation files. The 13 planning tests, nine negative sandbox controls, 178 requirements, 64 backlog tasks and 26 strict OpenSpec validations passed. Cross-check [task state](../../../tasks/STATUS.md) before continuing.

The next local engineering edge after foundation review is RG-P0-DATABASE. The existing disposable journey does not approve a product migration. Keep all original production prerequisites.
