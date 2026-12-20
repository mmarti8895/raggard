# Local v1 qualification

20 December 2026. [ADR 0015](../../../docs/adr/0015-phase-zero-qualification.md) extends the private component under [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md). See [contracts](../../../docs/contracts/README.md) and [the execution register](../../../docs/phase0/execution/parallel-tracks.md) for the parent requirements.

## Reproduce

Use uv 0.11.2 in a clean checkout. These are the [CI commands](../../../.github/workflows/foundation.yml). They use synthetic inputs. The first sync requires access to the pinned packages.

~~~sh
uv lock --check
uv sync --frozen --extra qualification --python 3.12.10
uv run --no-sync ruff check src tests/components tests/contracts
uv run --no-sync ruff format --check src tests/components tests/contracts
uv run --no-sync mypy src tests/components tests/contracts
uv run --no-sync python -m raggard.contracts.export --check
uv run --no-sync coverage run --branch --source=raggard -m pytest -q
uv run --no-sync coverage report -m --fail-under=100
uv build --wheel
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

## Integrated checkpoint

The lead reran `python3.12.exe -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch evaluation.labels.test_corpus` and the discovery command `python3.12.exe -B -m unittest discover -s evaluation/dependencies/<suite>` separately for distribution, recovery and layers. All 32 tests passed. Ruff lint and format passed for the seven affected evaluation files. The 13 planning tests, nine negative sandbox controls, 178 requirements, 64 backlog tasks and 26 strict OpenSpec validations passed. Cross-check [task state](../../../tasks/STATUS.md) before continuing.

The next local engineering edge after foundation review is RG-P0-DATABASE. The existing disposable journey does not approve a product migration. Keep all original production prerequisites.
