# Document portability

RG-P0-DOCUMENT-47, base 06c2599. Partial [task 4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024. After 1.1 and [Portability-45](../postgres-portability-45/REPORT.md), check the structured transform and serialization cases in the [migration plan](../maintenance-02/migration/REPORT.md). The lead owns the synthetic document fixture, its regression and this directory.

Compare an escaped pointer, an array patch and the UTF-8 document export with a separate standard-library reader. Require the same grant, document version, content and original byte span on replay. Reject protected edits and revoked reads. Keep the source immutable. Use the reviewed isolated profile with no database startup, external connector, provider call or application change. This does not qualify arbitrary repair, a production serializer, or a full transitive replacement.

## Observed December 20, 2026

The [isolated command](REPRODUCE.md) uses the reviewed WSL profile and the [38-wheel selection](../postgres-namespace-11/closure.json). It verifies the environment before importing jsonpatch 1.48, jsonpointer 3.12 and orjson 3.13.0. No PostgreSQL cluster starts. Each document takes its scope, source ID, revision and span from a different [actual checkpoint](../postgres-portability-45/observations.json). Text and notes are synthetic fixtures. The [reader](../../../../evaluation/dependencies/document_portability.py) uses only the Python standard library.

The patch changed a draft label and appended a second label using the escaped key `a~1b~0c`. A proposed owner field was rejected. The original serialized document stayed byte-identical. Both [exports](observations.json) were 153 bytes. The [regression](../../../../evaluation/dependencies/test_document_portability.py) independently rebuilt the exact UTF-8 bytes for each authorized scope. The slice [8,24) yielded “Café opens now.” Both cross-owner and revoked reads failed.

The empty reader returned no citation and failed to reject unauthorized reads. The first implementation also accepted duplicate keys and unexpected fields when the digest matched. The revised reader compares a canonical serialization with the input and checks the fixed shape. The 512-byte limit bounds this 153-byte fixture before parsing, including an intentionally oversized nested array. It is an evaluation limit only. The repeated isolated export produced the same records. Outside the temporary environment, the host and lab checks passed before and after each run.

Independent review verified the setup pins, compared the two exports to the original checkpoint scopes and ran nine offline document cases. Migration cost for this fixed format is limited to an explicit schema, UTF-8 canonicalization, a separate current grant and byte offsets. Arbitrary document schemas, general JSON repair, parent-library integration, persistent replacement storage and workflow recovery remain unverified. Task 4.2 stays open.

## Combined offline verification

Run from the repository root in PowerShell.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg47.coverage"
$files=@('evaluation/dependencies/document_portability.py','evaluation/dependencies/test_document_portability.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg47-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.test_document_portability evaluation.dependencies.test_mcp_closure evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_checkpoint_profile evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.test_verified_profile
uvx --offline coverage report --include='*document_portability.py,*test_portability_profile.py,*test_mcp_closure.py' -m --fail-under=100
~~~

All 56 tests passed with 100% coverage of the four changed Python files, 260 statements and 66 branches. Ruff formatting, lint and mypy passed.
