# RG-P0-DEPS-SINGER-08

OpenSpec `rg-p0-deps` task 3.4 covers CORE-009, CORE-011, CORE-012 and HUB-024. Task 1.1 is complete. The [compatibility review](../compatibility-04/REPORT.md) found no standalone receipt for the Singer wheel-only failure. This unit collects fresh evidence for that gap. The lead owns this directory and the linked status records.

Use the [retained input](../../dependency-results/resolution/singer-dspy.in) and a Python 3.12 Linux x86_64 resolver target. Require a positive DSPy wheel control, a specific Singer artifact diagnosis and a separate constraint check against the captured declarations. A timeout or generic resolution error is inconclusive. Do not install packages, build source, override dependencies, contact a provider or select a connector.

## Results on December 17, 2026

The [new resolver receipt](resolution.json) preserves the actual streams, exit codes, resolver identity, input hashes and arguments. The historical run still lacks its original console output. These observations apply to this run.

| Case | Exit | Observed result |
|---|---:|---|
| DSPy control | 0 | Direct resolution succeeded. The hashes include the retained [3.5.0 wheel](../../dependency-results/resolution/metadata/dspy.json) digest. |
| Retained pair | 1 | uv specifically reported that singer-python 6.9.0 has no usable wheels with source builds disabled. |
| Singer constraint alone | 0 | jsonschema 2.6.0 resolved. |
| DSPy constraint with the selected pin | 0 | jsonschema 4.26.0 resolved. |
| Combined constraints | 1 | uv found no intersection between the 2.x range and the 4.0.0 minimum. |

The pair failed at artifact selection. The final three checks isolate the separate version conflict using Singer's captured [setup.py excerpt](../../dependency-evidence.json) under `repositories/singer-io/singer-python/files/setup.py` and DSPy's retained `requires_dist`. The [candidate lock](../../dependency-results/resolution/candidate.lock) retains DSPy and jsonschema 4.26.0. Singer stays outside that environment. A wheel alone would leave the constraint conflict unresolved.

## Reproduction

From the repository root use uv 0.11.2 for Windows x86_64. For each case use the receipt's common command followed by the listed arguments. For a dash input send each stdin line as ASCII followed by LF. The pair uses the existing file directly. Git and Windows working-copy hashes differ only because of CRLF. Use a fresh temporary cache directory, no inherited package index settings, zero HTTP retries, a 12-second HTTP timeout and a 35-second process deadline per case. Compare the specific diagnostic and selected versions. Timings and index contents may change.

The first capture stopped while printing the pair's Unicode diagnostic to a Windows code page. The UTF-8 retry saved both streams separately. All five runs warned that 3.13.2 was the local build fallback because Python 3.12 was unavailable. Binary-only resolution disabled builds. The target flags describe a resolver query. No interpreter compatibility, source build, dependency installation, connector behavior or model execution was tested.

## Decision

Keep task 3.4 unchecked. Before using Singer, evaluate a separately locked connector environment or a compatible alternative with an exact tap, license review and replay, deletion and access-control checks. This evidence selects neither approach. The other four [compatibility topics](../compatibility-04/reconciliation.json) retain their prior limitations.

## Verification

A native Codex reviewer checked all five Git input hashes, the Windows input, uv executable and ten stream digests independently. The review found no material issue. DSPy's control emitted both a source hash and a wheel hash. It proves resolution only. No gstack review skill was available.

The lead checked the five outcomes, declarations, wheel digest, absence of Singer in the candidate lock and seven local report links. All passed. The Git SHA-256 of the LF receipt bytes is `6dd4c6a278ab241f15342f9c0a4cc7968a7344521a5fffb19f3c8969ab3f2e31`. Use Git blob contents for byte checks on CRLF hosts.

`openspec.cmd validate rg-p0-deps --strict` and `git diff --check` passed. `python -I -B scripts/sandbox.py` passed 170 requirement checks, 42 tasks and eight negative controls. `openspec.cmd instructions apply --change rg-p0-deps --json` reported 4 of 17 complete. This evidence-only change adds no runtime code or build target.
