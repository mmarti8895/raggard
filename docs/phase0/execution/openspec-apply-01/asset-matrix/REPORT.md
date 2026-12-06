# Asset coverage for OpenSpec task 2.1

The inventory and gap map is complete for the preserved evidence scope, pending independent review. Dependency acceptance remains blocked. The matrix grants no license, vulnerability, runtime, or production clearance.

Task `RG-P0-DEPS-OPENSpec-2.1-ASSET-MATRIX` implements inventory mapping for `rg-p0-deps:2.1`, under CORE-009, CORE-011, CORE-012, and HUB-024. Its prerequisite is the reviewed task 1.1 recovery. Ownership is limited to this evidence directory; the lead owns repository integration. Acceptance requires exact selected identities, explicit coverage limits, missing inputs, bounded follow-up owners, and verified source references. New research, candidate execution, dependency changes, and acceptance decisions are outside scope.

`coverage-matrix.json` records 74 selected evaluation archives with exact filenames, versions, SHA-256 hashes, source pointers, and gap IDs. These comprise 71 wheels and three amd64 native archives: `libpq5`, `postgresql-16`, and `postgresql-client-16`, each at `16.15-0ubuntu0.24.04.1`. Selection for evaluation does not imply adoption.

The original Python CycloneDX export remains unchanged at 71 components and 132 dependency edges. Its component records omit hashes and licenses; the preserved adjacent artifact bindings carry the wheel hashes. It is partial Python evidence, not a product SBOM. This map adds no native, vendored, runtime, model, or image component to that export.

The native inventory preserves 134 ELF member records, including 16 from 14 wheel packages. Its 119 notice records comprise 86 wheel texts, three archive copyright files, and 30 host copyright texts. Notice presence does not establish distribution obligations or approval.

The 30 historical host binary/architecture rows map 43 library paths with recorded hashes. These are direct loader-cache candidates from the prior host, not current-host verification or measured runtime linkage. Of 218 dependency observations, 181 have multiple candidates, 36 have one, and one has none. Seven `/lib32` candidates were outside the permitted roots. Missing `libLLVM-17.so.1` identifies no installed LLVM version and does not prove that PostgreSQL uses its optional JIT module.

The matrix retains all 13 native unresolved records. Two DSPy provenance files declare lm15 and model-metadata origins; their text and hashes remain declaration evidence. Static dependencies, nested vendored components, source correspondence, and build provenance remain incomplete for the selected artifacts. The historical native advisory scope contains 33 package rows across 17 source groups. Its unsupported Pop systemd mapping, source discrepancies, and binary-applicability limits remain open. No advisory was refreshed here.

Five asset families lack a frozen exact selection in the cited evidence: Deno/Pyodide/WASM assets, the target Python/OS runtime set, model assets or hosted revision, embeddings, and container images/layers/services. Their unknown versions, licenses, and digests remain null. The observed `gpt-6.2-sol` catalog name is not a frozen permitted model or a successful inference result. Billing remains unverified, and paid evaluation remains capped at $0.

The 11 gap records name proposed bounded owner roles, acceptance evidence, and OpenSpec task IDs. Task 2.2 owns the PostgreSQL fix disposition; 2.3 owns sqlite-vec distribution obligations; 2.4 owns native, host, LLVM, and vendored gaps. Task 2.5 owns new runtime/model/image evidence before 5.1 freezes permitted inputs. Tasks 3.2 and 3.4 retain runtime and compatibility work; 4.1, 4.2, and 6.1 retain governance and independent acceptance. Source-license recovery for sqlite-vec stays separate from its unresolved embedded wheel notices. These owner roles are proposals for lead assignment, not claims of assigned or completed follow-up work.

All 74 selected payload paths and four disposable environment paths remain absent. Historical identity and test receipts remain useful, but the missing bytes cannot be rehashed or executed. Follow-up work needs the same verified inputs and its existing execution guards. No replacement version is selected by this map.

`input-hashes.json` records SHA-256 hashes for 21 source files. `verification.json` records the actual successful offline mapping command and checks. It also records two corrected inspection/serialization failures. The final command exited 0:

```sh
python3 -I -B /tmp/raggard-openspec-apply-01/asset-matrix/build_matrix.py
```

Verification compared identities and hashes across the source inventories, selection, SBOM bindings, and recovery; checked all follow-up task IDs; and rechecked missing paths. No candidate or product tests ran. The historical SBOM schema validation was not replayed. Pstack technical-writing and unslop guided the prose. Independent review and lead integration remain the next actions.

`MANIFEST.sha256` freezes this report, the matrix, the generator, and the verification/input records. From this directory, `sha256sum -c MANIFEST.sha256` verifies those output bytes. Source hashes describe this snapshot; later intentional task-state edits require separate integration evidence.
