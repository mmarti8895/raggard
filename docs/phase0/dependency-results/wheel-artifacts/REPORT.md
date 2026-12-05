# RG-P0-DEPS-ARTIFACTS-02 artifact evidence

The bounded artifact collection is complete for the existing 71-pin Python candidate lock. Full RG-P0-DEPS acceptance remains incomplete. The collector exits 2 because sqlite-vec 0.1.9 supplies no embedded license text in the selected wheel. This is preserved evidence, not a waived finding.

## Actual results

- Selected 71 compatible wheels from retained metadata using the retained pip 24.0 compatible-tag list for Python 3.12.3 and Linux x86_64. Every selected SHA-256 is already allowed by candidate.lock. No versions changed.
- Retained 24,305,091 bytes. Eight wheels came from previously verified local artifacts and 63 came from exact public files.pythonhosted.org URLs. Sandbox DNS failed. The approved retry completed. No candidate was installed or imported by this lane.
- Verified all 71 complete-wheel hashes against retained registry metadata and the lock. Verified every included RECORD member hash and size in all 71 wheels. These checks do not establish publisher identity, source equivalence, vulnerability absence, or reproducible builds.
- Collected 86 embedded license, notice, and copyright files with their byte hashes. Their obligations remain unreviewed. sqlite-vec is missing embedded license evidence. Its wheel contains only its Python initializer, vec0.so, METADATA, WHEEL, top_level.txt, and RECORD. Its metadata declaration is not substituted for license text.
- Found native members in 14 packages. The collector records those filenames and leaves native and vendored closure unreviewed for every artifact. A filename census cannot detect every statically linked dependency or vendored source tree.
- Produced a Python wheel artifact inventory. This is not an installed, CycloneDX, SPDX, container, runtime-asset, model, or complete product SBOM. The lead owns installed-environment evidence.

## Tests and corrections

The original inspector was an unqualified research script. It used assert for digest and package-identity checks. Six CLI tests ran against that script under Python -O. The valid fixture passed. Five negative cases failed because corrupt bytes, mismatched names or versions, missing license evidence, and an unsafe archive member were accepted. The test run exited 1.

The corrected collector uses explicit exceptions for integrity failures. Missing license evidence produces a retained report and exit 2. It never emits a dependency approval. The initial nine tests passed with exit 0. The independently reviewed final suite now has 13 passing tests. They cover those six cases, embedded RECORD mismatch, British LICENCE spelling, and explicit License-File paths whose names do not match filename heuristics. A synthetic initializer raises if imported. It remains inert during the positive control.

The first real collection missed tqdm's LICENCE file. Two added regression tests failed with the initial collector and passed after correction. The final report names only sqlite-vec as missing embedded license evidence.

The same frozen inputs produced byte-identical inventory output on a second run. Both inventory runs exit 2 deliberately. See verification-evidence.json for exact commands, exit codes, and log hashes. The final inventory SHA-256 is 8313756af302a4c40aad8bafe29a5a769f50e95b0c3c0ef087ae63872cfb7cb7.

## Independent review correction

Review finding RG-P0-DEPS-REVIEW-02-F1 found that missing WHEEL and RECORD files did not stop the initial collector. Its positive fixture also lacked both files. The pre-fix script, tests, reports, and logs remain under pre-review-fix/. The reviewer independently froze the earlier file hashes in its audit directory.

The positive fixture now contains real wheel metadata and a complete RECORD with correct member hashes and byte sizes. It asserts record_validation is verified. Four new behavioral cases reject missing RECORD, missing WHEEL, unsupported Wheel-Version, and a Tag that disagrees with the filename. All four fail against the preserved pre-fix collector. They pass after the explicit required-metadata checks. The complete final suite has 13 tests, zero failures, and zero errors.

The collector validates Wheel-Version 1.0, Root-Is-Purelib, and expanded filename and WHEEL tag agreement. It requires RECORD before examining all member hashes and sizes. All 71 real wheels pass these checks. Repeated inventory output is byte-identical and still exits 2 for the separate sqlite-vec license-evidence gap. Final independent rerun is pending after this handoff freeze.

## Artifact map

- inspect_python_artifacts.py owns non-executing wheel inspection and explicit unresolved states.
- test_inspect_python_artifacts.py exercises the public command with synthetic wheel bytes.
- legacy_inspect_artifacts.py preserves the original research control.
- select_and_fetch_wheels.py selects and fetches exact wheels from retained metadata and hash locks. It rejects alternate URL hosts and redirects. It does not run a resolver or install packages.
- selected-wheels.json records the exact filename, URL, digest, size, metadata digest, lock digest, and compatible-tag input digest.
- python-artifact-inventory.json records metadata, embedded license text, internal RECORD verification, and native or vendored filenames.
- fetch-evidence.json records each artifact source. logs/ retains failed sandbox retrieval, approved retrieval, red controls, and green tests.
- wheels/ contains the selected public bytes. These 24 MB need not be copied into the repository. The exact-byte retrieval script, manifest, metadata, and hashes must remain durable.

## Initial read-only recovery findings

Before this lane wrote anything, independent stdlib reads checked all 280 entries in docs/phase0/execution/artifact-manifest.json, all 71 retained metadata hashes, all 53 maintenance-source hashes, and all 11 original downloaded artifact hashes. No mismatch was found. Current candidate pins matched the 71-package inventory. The two prior fixed-store and MCP environments contained a union of 55 candidate identities. The lead has since installed the full candidate environment separately.

The previous reproducibility guide covers SQLite and MCP commands at evaluation/dependencies/README.md:9-22. The artifact inspector existed only in /tmp despite docs/phase0/dependency-results/dependencies/specialist-report.md:39 saying its exact script was retained. This lane supplies the missing durable artifact-inspection tooling.

The retained reports already distinguish declarations from closure. See docs/phase0/dependency-results/REPORT.md:20 and eval/manifests/dependencies.json:11-18. Every one of the 71 original license_closure values was unverified. No declared license field was entirely absent, which still does not prove that license text or redistribution obligations are complete.

The original research records support conditional reuse of maintained HTTP, schema, MCP, and SQL components behind narrow adapters. See dependencies/maintenance-review.md:23-31 beneath the retained dependency-results directory. They support keeping DiskCache unresolved and avoiding durable reliance on pickled cache contents. This collector does not change that adoption recommendation.

## Remaining independently actionable tasks

1. RG-P0-DEPS-LICENSES-03 can recover exact upstream sqlite-vec license text and establish correspondence to the selected 0.1.9 artifact. It can classify the 86 collected files and identify native or vendored obligations. Own docs/phase0/dependency-results/licenses and focused evaluation fixtures. Prerequisites are selected-wheels.json, retained metadata, and this inventory. Acceptance requires artifact-linked license evidence and explicit unresolved entries. Verification must rerun the collector and independently compare each cited source hash. Product distribution approval is a separate decision. No model selection is needed for evidence collection.
2. RG-P0-DEPS-NATIVE-03 can inventory native dependencies for these exact wheels and the chosen libpq build. Own a native-artifact ledger and its inspection fixtures. Prerequisites are the selected wheel bytes and an explicit libpq artifact choice. Inspect native binaries without loading them. Record static-link uncertainty rather than treating an ELF dependency list as complete. This needs no provider call. A full native license and advisory pass is not supplied here.
3. RG-P0-DEPS-HTTP-03 can execute the exact FastAPI 0.165.1 and OpenTelemetry 1.46.1 combination in a credential-free in-process ASGI fixture. Own evaluation/dependencies/test_fastapi_otel.py and a separate result directory. Source compatibility alone is recorded at dependencies/maintenance-review.md:43. Acceptance requires actual enabled logging and successful request handling with no provider or external network path. A planned verification command is the candidate interpreter with -I -B running that fixture. The fixture does not exist in this lane.
4. DSPy startup and disabled-cache tests are independently actionable after installation of the exact environment. The security lane owns them. The retained minimum behavior is security/cache-review.md:43. This artifact lane supplies the exact DiskCache wheel and does not claim its advisory is fixed.

All follow-ups inherit CORE-009, CORE-011, CORE-012, and HUB-024. They are proposed bounded task records for lead integration, not additions silently made to the canonical backlog. Full model, runtime, image, native, license, behavioral, and production acceptance remain outside this lane. No benchmark or production permission is inferred from this result.

## Method and limits

Pstack how grounded the existing evidence flow. Model the Domain shaped one package record with its selected artifact and distinct license-evidence status. Build the Lever produced a rerunnable collector. Test Behavior, Not Implementation led to actual CLI calls and literal observable results. TDD preserved failing controls before fixes. Blast-radius verification exercised Python optimization and confirmed that the real 71-wheel set produces deterministic output without package imports.

The throughput checkpoint put failing controls and exact wheel selection first. All writes stayed under /tmp/raggard-resume-02/artifacts. The parent owns independent cache and PostgreSQL work and repository integration. The smallest safe decomposition is one collector owner because selection and inventory share artifact identities. Architect fan-out was skipped for this bounded inherited design and the parent-assigned ownership lane. No production architecture changed. Independent review of this lane remains the lead's integration responsibility.
