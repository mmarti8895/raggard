# Local request contract

Task 1.1 of rg-p0-foundation, base 7cc430c, 20 December 2026. The [private
decoder](../../../src/raggard/contracts/query.py) implements the query example in
[PRD section 8](../../../PRD.md) under [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md).
This component does not create an endpoint or change the Nexus request format.

## Integration boundary

Use `decode_query(raw, limits, remaining_ms=remaining)` on request bytes. The adapter supplies
trusted `BudgetLimits` after combining operator, tenant and other current restrictions.
It also supplies the remaining positive milliseconds before the original deadline. The decoder
reduces timeout to the smaller allowance and rejects any caller increase, including an attempt
to restore time already spent. Enforcing the deadline during execution and rechecking source
permissions remain separate adapter and broker duties. A source selection never grants access.

The first design review kept the records frozen, the source order explicit and identity outside
the request. The second bound the local subset to 16 KiB of UTF-8, 500 Unicode code points and
1–20 unique IDs of 1–64 ASCII letters, digits, underscores or hyphens. Only auto routing, grounded
answers and a null or absent historical timestamp are accepted. Depth and paid cost are zero.
Tool calls, model calls, time and token limits start at the PRD ceilings and only decrease.

The [generated schema](../../../docs/contracts/local-query.schema.json) records the static shape.
Use the decoder for duplicate keys, valid UTF-8 and Unicode, wire size, strict integer syntax,
current limits and deadline checks. For example JSON Schema can regard 1.0 as an integer, while
the decoder rejects it. Independent review highlighted trailing newlines in source IDs. Both the
record and schema now reject any forbidden character, independent of end-anchor behavior.

## Verification

The first test failed on the absent module. The ID regression exposed a missing schema exclusion.
After implementation and typing corrections the [six tests](../../../tests/contracts/test_query.py)
passed on Python 3.12.10 and the offline coverage runner. They exercise the actual PRD example,
immutable records, explicit scope, malformed JSON, non-finite numbers, exact byte limits,
expired deadlines, reduced ceilings and deterministic schema generation. Coverage included
71 implementation statements and 22 branches plus 74 test statements and 22 branches, all covered.
Ruff, formatting, mypy and strict OpenSpec validation exited 0.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH='src'
$env:MYPYPATH='src'
$env:COVERAGE_FILE="$env:TEMP/rg-query.coverage"
$files=@('src/raggard/contracts/query.py','tests/contracts/test_query.py')
python3.12.exe -B -m unittest discover -s tests/contracts -p test_query.py
uvx --offline coverage run --branch -m unittest discover -s tests/contracts -p test_query.py
uvx --offline coverage report -m --include='*query.py' --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rgcontracts-mypy" --explicit-package-bases --check-untyped-defs @files
openspec.cmd validate rg-p0-foundation --strict
~~~

For an intentional schema revision, review the changed contract first. Regenerate with
`python3.12.exe -B -c "from pathlib import Path; from raggard.contracts.query import schema_json; Path('docs/contracts/local-query.schema.json').write_bytes(schema_json().encode())"`
and review the diff. The current LF SHA-256 is `cbc51aa0e628013ac80a9f3cfb7b1040b67f36d6d5ea62400facdcdfc639bc89`.
Full transport, authentication, idempotency and production qualification remain open.
