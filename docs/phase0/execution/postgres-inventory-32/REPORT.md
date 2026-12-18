# Current PostgreSQL Python inventory

RG-P0-DEPS-INVENTORY-32, December 18, 2026. Partial evidence for tasks 2.4 and 2.5 after 1.1, 2.1 and 2.3. Covers CORE-009, CORE-011, CORE-012 and HUB-024. Base 46510e6a17770193f4b71f441ea36943ce679a71. The lead owns the generator, tests, inventory and tracking records. The historical 71-component export remains unchanged.

## Observations

The [CycloneDX 1.5 inventory](python.cdx.json) covers the [active lock](../../../../evaluation/dependencies/postgres.lock) for CPython 3.12.3 on Linux x86_64. Six direct requirements reach 60 packages through 115 package edges and six root edges. All retained outgoing package edges match the historical graph. The PyJWT crypto extra is enabled. No candidate package was executed or installed for this check.

The lead reused matching local wheels and obtained missing files using PyPI release metadata and files.pythonhosted.org. All bytes matched the exact lock and [retained wheel bindings](../resume-05/sbom/artifact-bindings.json) before inspection. Name comparison uses Python package normalization. The generator records declared license expressions or original legacy license names. Each component carries its wheel hash and Python requirement. Properties prefixed with raggard:notice, raggard:elf and raggard:sbom contain member paths and SHA-256 values.

Independent inventory verification used a separate parser and target marker traversal. It reproduced all identities and edges. Independent engineering review checked all 102 member hashes and coverage of declared license files. The 81 candidate notices include four AUTHORS files. Fourteen ELF members occur in 12 wheels. Seven embedded inventories occur in six wheels. Review accepted the bounded inventory only.

## Outstanding evidence

The final replay additionally inspected 242 top-level embedded component rows before deduplication. These are upstream declarations. They do not prove which libraries loaded. Retain the following work under the [asset matrix](../openspec-apply-01/asset-matrix/REPORT.md).

- 2.4a. Reconcile cryptography's embedded OpenSSL 4.1.1 source digest with the exact notice, build and advisory records. The embedded row omits licenses. That omission alone establishes no license violation.
- 2.4b. Establish source correspondence for seven local cryptography 0.51.1 Rust entries without individual hashes. The replay test lists their names. Keep all vendored and native obligations open until reviewed, including derivative builds and the historical LLVM gap.
- 2.5a. Supply exact proposed runtime, image and model identities with distribution scope before qualification. No approved immutable selection was found in the matrix. No inference, authentication or paid activity occurred.

## Reproduce

Set RG_WHEELS to a directory of the original wheel filenames from the bindings filtered by postgres.lock. On this machine it is the rg-inventory32 directory under the user temporary directory. The verifier reads each archive without extraction. A missing input fails the run. Use a populated tool cache. The verification interpreter was Python 3.13.2 on Windows.

```powershell
$env:RG_WHEELS = Join-Path $env:TEMP 'rg-inventory32'
$env:COVERAGE_FILE = Join-Path $env:TEMP 'rg32.coverage'
$uv = @('run','--no-project','--offline','--with','packaging==26.4','--with','jsonschema==4.26.0','--with','coverage','python')
uv @uv -m coverage run --branch -m unittest evaluation.dependencies.verify_postgres_inventory
uv @uv -m coverage report --include='*postgres_inventory.py' --fail-under=100
$files = @('evaluation/dependencies/postgres_inventory.py','evaluation/dependencies/verify_postgres_inventory.py')
uvx --offline ruff check $files
uvx --offline ruff format --check $files
```

The test rebuilds the full document and compares it to the frozen JSON. Offline schema validation passed. Negative checks rejected changed wheel bytes, invalid schema, inconsistent bindings, incompatible metadata and unreachable packages. Eight tests passed with coverage.py 7.18.0 covering 149 statements and 50 branches without misses. Both Ruff checks passed.

## SHA-256 of LF-normalized repository files

```text
2e4f2bbca5555f23738f1708f3ac5b7ae0538d08b316ad4859c7679ed1cb51f0 evaluation/dependencies/postgres.in
834f00544320a226710f30707541f554c98ca1a69efe8b0ec6fc96752c9b578d evaluation/dependencies/postgres.lock
b2f8a7281903600d778d14092f799c2374e5cc7e9b8a79fa2c35e3d4cb766feb evaluation/dependencies/postgres_inventory.py
80591ded57a5d0315c15c9c48e845b0df74f750e014bce41dde7487a74937982 evaluation/dependencies/verify_postgres_inventory.py
70950d5f580ce6e2f77db318e5622df93378a2d17ceb206f9067914e644662ae docs/phase0/execution/postgres-inventory-32/python.cdx.json
56af4850472d4d4af7a992bf262b00b440d9bf58f09d1047967e8838f0ee877f docs/phase0/execution/resume-05/sbom/artifact-bindings.json
a00fcba23a44b72179ac1f288be4c3529b59f6e1b3719709a40685f177516b46 docs/phase0/execution/resume-05/sbom/bom-1.5.schema.json
02ff669d567cbb657401770d0110e45d0bfdf129af4dc85a37f1ea0b98b55fad docs/phase0/execution/resume-05/sbom/python-evaluation.cdx.json
```
