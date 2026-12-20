# Document schema portability

RG-P0-SCHEMA-52, December 20, 2026. Partial [task 4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024. This unit owns this directory and the [offline checks](../../../../evaluation/dependencies/test_schema52.py). It follows the [migration assessment](../maintenance-02/migration/REPORT.md) and consumes both [Document-47 exports](../document-portability-47/observations.json).

## Scope and design

First review selected a closed six-field document and nested notes object with a single external field name. The reader must keep the original owner, source, revision and UTF-8 span. Second review separated schema and grant checks. Each changed input receives its own matching synthetic digest under the expected key, except the revoked case. An unchanged digest on changed bytes would mask differences between validators.

The [live procedure](REPRODUCE.md) uses the same guarded interpreter and wheel profile as Document-47. It verifies both input pins and the prior launcher. The candidate uses strict Pydantic validation followed by byte comparison against canonical serialization. The independent [standard-library reader](../../../../evaluation/dependencies/document_portability.py) consumes the same bytes. The contract is the observable result of each whole reader. No application, provider, live grants or persistent data changed.

## Results

The empty receipt failed all three initial checks. The isolated run produced [the receipt](observations.json) with Pydantic 2.14.4 and pydantic-core 2.50.5. The generated schema requires every exported field, rejects extra properties on both objects and contains a single local reference. Both 153-byte records survived validation and serialization unchanged. Both readers recovered “Café opens now.” from the original byte interval [8, 24).

Each reader rejected 13 cases per owner. Cases covered duplicate fields at both levels, an extra field, the internal label name in place of the external alias, numeric string and Boolean coercion, excessive nesting of the notes list, a remote reference in place of notes, oversized bytes, reversed key order, an extra span element, a different owner and withdrawn authority. The schema shape limits nesting in this fixture. The remote reference remained inert. Canonical reserialization enforces exact input bytes, including rejection of duplicate keys.

Three in-memory receipt edits independently failed the offline checks. They changed one duplicate rejection to acceptance, substituted a remote schema reference and replaced one owner's bytes with the other's. The original receipt passed. The child digest is reconstructed from the launcher, pinned reader and test body.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP rg52.coverage
$test='evaluation/dependencies/test_schema52.py'
uvx --offline ruff check $test
uvx --offline ruff format --check $test
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg52-mypy" --explicit-package-bases --check-untyped-defs $test
uvx --offline coverage run --branch -m unittest evaluation.dependencies.test_schema52 evaluation.dependencies.test_document_portability
uvx --offline coverage report --include='*test_schema52.py' -m --fail-under=100
~~~

13 tests passed, four schema checks and nine reader regressions. The new Python test file covered all 54 statements and eight branches. Ruff lint, formatting and mypy passed.

## Migration limits

For these two records a replacement requires mapping one alias, strict field validation and one canonical encoding per document. No data rewrite was necessary. A general migration still requires reviewed rules for every schema, integration with each actual parent, and independently qualified artifacts. The experiment did not evaluate arbitrary schema resolvers, deep untrusted inputs, schema evolution, failure reason equivalence or unchanged behavior in a production service. Keep 4.2 open.
