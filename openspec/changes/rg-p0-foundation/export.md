# Private schema checks

RG-P0-FOUNDATION 1.3, 20 December 2026, base c8afe73. This covers the local query and citation shapes only. [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md) keeps the production gates closed.

Run the read-only check from the checkout root in PowerShell. It needs Python and no additional packages.

~~~powershell
$env:PYTHONPATH='src'
python3.12.exe -B -m raggard.contracts.export --check
~~~

Exit 0 means the [query](../../../docs/contracts/local-query.schema.json) and [citation](../../../docs/contracts/local-evidence.schema.json) files match their generators. The checker accepts LF or uniform CRLF for Git on Windows. A missing, unreadable or changed file yields exit 1 with the affected name. Invalid arguments yield exit 2. Review any mismatch against the contract. The command never rewrites a file.

The [generator](../../../src/raggard/contracts/export.py) requires explicit review of added or removed citation fields. The schema describes a private serialized citation for a selected local source. Its binding includes internal authorization metadata. Never accept this binding as a grant or send it to clients. [Disclosure](evidence.md) still checks current access, original bytes, line, byte range, full digests and freshness.

The static local profile reuses the [query](query.md) source ID rule. Other labels have a conservative ceiling of 16,384 characters each, using the local query byte budget as an upper bound on character count. Byte offsets use the [source worker](../../../nexus/agents/folder.mjs) ceiling of 100,000 characters times four UTF-8 bytes. These export bounds leave the in-memory records unchanged. Use a format checker for UTC RFC 3339 calendar validation. Serialized Python timestamps support up to six fractional digits.

## Verification

The initial tests failed on the missing module. Checking before generation reported the missing citation file. A further test reproduced acceptance of a trailing newline in a UTC timestamp, now rejected. The [tests](../../../tests/contracts/test_export.py) check field drift, missing files, malformed bytes, altered limits, line endings, argument errors and read-only behavior.

~~~powershell
$env:PYTHONPATH='src'
$env:MYPYPATH='src'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg-contracts-export.coverage"
$files=@('src/raggard/contracts','tests/contracts')
python3.12.exe -B -m unittest discover -s tests/contracts
uvx --offline coverage run --branch -m unittest discover -s tests/contracts
uvx --offline coverage report -m --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rgcontracts-export-mypy" --explicit-package-bases --check-untyped-defs @files
openspec.cmd validate rg-p0-foundation --strict
~~~

On Windows, both test runs passed 22 tests. Coverage included all 500 statements and 110 branches in the four modules and four test files. Ruff lint, formatting, mypy, the local drift check and strict change validation passed. Citation SHA-256 with LF is `ce9548524e3756d24c1c84719f750ba1cebf37897eafb1caaaea1d657a2a1fcb`.

An additional offline check used the cached jsonschema 4.26.0 Draft 2020-12 validator on both schemas, the PRD query and the Unicode handoff citation. Both examples passed. All 12 modifications failed validation. They covered caller identity, empty and oversized IDs, extra fields, an incomplete digest, a trailing newline or non-UTC offset in a timestamp, an invalid source ID and four invalid locator fields. This check added no dependency.

Task 1.3 remains open for the remaining domain records, public transport parity, frozen build and CI. The local command exercises the backlog module directly. It does not verify a locked uv environment.

## Repeatable component tests

RG-P0-FOUNDATION 1.3, f5c38bd, 20 December 2026. The [request regression](../../../tests/contracts/test_query.py) first showed that adding a request field left the exported schema unchanged. Schema generation now stops when the field names differ. The [component tests](../../../tests/components/test_foundation.py) validate both saved schemas with Draft 2020-12. The cached validator initially accepted February 30 without its optional date-time checker. A test-local calendar check now complements the schema's UTC pattern.

- The PRD section 8 query passed. Both the schema and decoder rejected seven invalid variants. The decoder also rejected the valid example when the deadline or tool allowance fell below its request.
- The Unicode citation passed with both UTC spellings. Eleven invalid variants failed. Disclosure returned the exact quote with a current grant and stopped on changed source bytes or a missing grant.
- Independent Codex review found that the first source substitution also invalidated the byte range. The revised test changes one byte before the quote, preserving its bytes, offsets and line. The full suite passed again.

Run from the checkout root with cached development tools on Windows. The validator is used only by the component tests.

~~~powershell
$env:PYTHONPATH='src'
$env:MYPYPATH='src'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:COVERAGE_FILE="$env:TEMP/rg-foundation-parity.coverage"
$files=@('src/raggard/contracts','tests/contracts','tests/components')
$runner=@('run','-q','--offline','--python','3.13','--with','jsonschema==4.26.0','--with','coverage==7.18.0','--with','mypy==1.18.2')
python3.12.exe -B -m unittest discover -s tests/contracts
python3.12.exe -B -m raggard.contracts.export --check
uv @runner coverage run --branch -m unittest discover -s tests/components
uv @runner coverage run --append --branch -m unittest discover -s tests/contracts
uv @runner coverage report -m --fail-under=100
uv @runner mypy --cache-dir "$env:TEMP/rg-foundationcheck" --explicit-package-bases --check-untyped-defs @files
uvx --offline ruff check @files
uvx --offline ruff format --check @files
openspec.cmd validate rg-p0-foundation --strict
~~~

All commands exited 0. Python 3.12.10 passed 23 contract tests and the read-only export check. The Windows cache lacked a Python 3.12 rpds-py wheel, so Python 3.13.2 ran the four component tests and 23 contract tests under coverage. All 580 statements and 120 branches across nine files ran. Ruff 0.17.7 and mypy passed. The saved schemas were byte-identical to d4cdac1. The database harness, Nexus, runtime checks and all 13 [live captures](../archive/2026-12-20-rg-p0-local/journey.md#live-results) were unchanged, so the prior five journeys and three revocation checks still apply.

This verifies private examples only. Field names alone cannot establish type equivalence. Task 1.3 remains open for the other records, public transport parity, accepted build lock and CI.
