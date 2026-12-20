# Publication signatures for native Python distributions

RG-P0-DEPS-NATIVE-37 · December 18, 2026 · base 3a2b2ea · CORE-009, CORE-011, CORE-012 and HUB-024. Partial task 2.4 after 1.1 and 2.1. This extends the [Native-33 publication inventory](../native-33/publication.json) without changing the historical observations or the [Native-36 package evidence](../native-36/REPORT.md).

## Findings

The [offline test](../../../../evaluation/dependencies/verify_publication.py) checked the exact 12 wheel and source distribution pairs against the [wheel SBOM](../native-33/python.cdx.json), [source records](../native-33/sources.json) and [publication receipt](publication.json). The receipt's LF-normalized SHA-256 is `d9b3c68a63e7349da090f9f5bbf1dd9d278027809f13ad2eed8b68d4eef8afe7`.

- Eight pairs passed all 16 signature checks. Each pair shared a GitHub repository, workflow URI, ref and revision. charset-normalizer, orjson, ormsgpack, rpds-py, uuid-utils, websockets and xxhash used tag refs. Cryptography 51.0.1 used refs/heads/main. Do not substitute that publishing revision for the release source tag.
- The wheel and source provenance endpoints for cffi, pydantic-core, PyYAML and zstandard returned HTTP 404 on December 18. These pairs have verified artifact hashes only. Offline replay checks the saved status records without making new HTTP requests.
- Repository names were cross-checked against wheel metadata. The expected workflows came from retained publisher metadata and are pinned in the receipt. This verifies consistency with those identities. It does not separately establish publisher authorization or enforce the GitHub environment. The [PyPI publish v1](https://docs.pypi.org/attestations/publish/v1/) predicates contained no build details. Matching signatures cannot establish that a wheel was built from its paired source archive or identify its statically linked libraries.

## Replay

Start with the [Native-33 cache](../native-33/REPORT.md#replay). Under RG_QUALIFICATION use native-33/rg-inventory32 for wheels and native-33/rg-native33-sources for NAME.tar.gz and NAME.provenance.json. For each signed source distribution retain the response from sdist_url in native-37/NAME.json. NAME is the top-level package key in publication.json. Acquisition used a 14-second timeout and a 1 MB response limit. The test checks response digests before parsing. Preserve the original bytes if a live response changes.

Run from the repository root in PowerShell with Python 3.13.2 and the cached verification tools. The verifier uses production Sigstore trust material available offline without refreshing TUF. The uv environment is temporary. No evaluated wheel is installed from the qualification cache.

~~~powershell
$env:RG_QUALIFICATION = Join-Path $env:LOCALAPPDATA 'Raggard/qualification'
$env:COVERAGE_FILE = Join-Path $env:TEMP 'rg37.coverage'
$env:PYTHONDONTWRITEBYTECODE = '1'
$uv = @('run','--no-project','--offline','--python','3.13','--no-build','--with','pypi-attestations==0.0.32','--with','sigstore==4.6.0','--with','coverage','python')
uv @uv -m coverage run --branch -m unittest evaluation.dependencies.verify_publication
uv @uv -m coverage report --include='*verify_publication.py' --fail-under=100
uvx --offline ruff check evaluation/dependencies/verify_publication.py
uvx --offline ruff format --check evaluation/dependencies/verify_publication.py
uv run --no-project --offline --python 3.13 --no-build --with pypi-attestations==0.0.32 --with sigstore==4.6.0 --with mypy==1.18.2 mypy --cache-dir "$env:TEMP/rg-native37-mypy" --explicit-package-bases --check-untyped-defs --follow-imports=silent evaluation/dependencies/verify_publication.py
~~~

One replay test passed with 68 statements and six branches covered, zero misses. Every signed artifact rejected a changed digest and a different workflow, for 32 negative controls. Independent Codex review reproduced the signature and rejection results and checked the wheel identities. Review prompted a direct SBOM comparison in the replay. The final replay, Ruff, formatting and mypy passed. The [Native-35 regression commands](../native-35/REPORT.md#replay) passed 17 tests with 100% statement and branch coverage.

## Acceptance

Keep task 2.4 open. Obtain build records for the exact wheels including vendored inputs, reconcile remaining [advisory dispositions](../native-34/REPORT.md#advisory-and-acceptance-limits) and verify the final installer payload and corresponding-source delivery. No production dependency, release decision or installed package changed.
