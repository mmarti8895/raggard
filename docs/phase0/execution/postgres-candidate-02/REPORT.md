# PostgreSQL 16.16 qualification preparation

RG-P0-PG-CANDIDATE-02 prepares the installed PGDG candidate for future qualifier work. The [manifest](../../../../eval/manifests/postgresql-pgdg16-candidate.json) and [evaluation contract](../../../../evaluation/dependencies/postgres_controls/PGDG16-CONTRACT.md) are separate from the historical 16.15 profile. No evaluator consumes the new manifest yet. No baseline was promoted.

The owner selected this preparation path after the OpenSpec apply pause. The lead owned every edit. Native specialists performed a read-only guard inventory and an independent engineering review. Pstack Prove It Works required checks against the retained bytes. The installed gstack engineering-review guidance supplied the independent review criteria.

[Independent review](independent-review.md) returned PASS for preparation only. Its namespace prerequisite was incorporated and the final delta was reviewed. This bounded preparation is complete. Runtime qualification remains pending.

## Observed results

| Check | Result | Evidence |
|---|---|---|
| Retained PGDG signature | PASS | `input-verification.log` records VALIDSIG for B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8. This authenticates the retained snapshot, not fresh metadata. |
| Index and archive bindings | PASS | Signed release binds both compressed indexes. Index records match all three exact package identities, archive hashes and sizes. |
| Installed snapshot | PASS | All 1,942 regular-file hashes and two symlinks match the retained inventory. No extra installed members were found. |
| Independent archive comparison | PASS | Reviewer separately compared the 1,944 installed members with authenticated archive contents, including regular-file modes. |
| Historical executable bindings | PASS | Six pinned source/input files remain unchanged. Existing 16.15 guards were preserved. |
| Observation-oracle regression | PASS | 13 existing tests passed under optimized Python. These tests do not execute PostgreSQL. |
| Planning | PASS | 170 requirements, 42 tasks and eight negative controls passed. |
| OpenSpec | PASS | Strict validation passed. Progress remains 4/17. |
| Candidate runtime qualification | BLOCKED | Exact Python environment and wheel directory are missing. New profile support and candidate-specific regressions are not implemented by this preparation. |

The first snapshot-check attempt used one extra parent traversal and failed to locate the keyring. The failed log is retained as `input-verification-attempt-01.log`. The corrected script passed. This was a document-verification path error, not an artifact mismatch.

## Contract decisions

The future runner must explicitly select a trusted, digest-pinned profile and use separate native, wheel and environment locations. It must reject invalid inputs before importing dependencies or running candidate binaries. Version numbers alone cannot establish identity. The mapped libpq path must match the selected library.

The installed tree has no `libpq.so` linker alias. Discovery must be proved without modifying the tree, or a reviewed amendment must bind an alias before creation. Namespace checks additionally need the locked LangGraph packages and a reviewed owned-socket path adaptation. The manifest records missing input locations as null rather than guessing them.

The contract preserves all 13 existing behavioral classifications and requires candidate-specific provenance, identity, interruption and namespace regressions. It also identifies the separate index, RLS, authorization, encryption, recovery and replacement work. An observation suite cannot grant dependency acceptance.

## Reproduction and limits

From the repository root, run these checks:

```sh
bash docs/phase0/execution/postgres-candidate-02/verify-preparation.sh
python3 -I -B -O evaluation/dependencies/postgres_controls/test_qualify.py ObservationOracles
OPENSPEC_TELEMETRY=0 openspec validate rg-p0-deps --strict
python3 -I -B scripts/verify_planning.py --self-test
git diff --check
```

The snapshot script checks these reviewed local records. It is not a hardened runner or a replacement for pre-execution provenance checks. Missing or changed local inputs must fail; restore exact bytes before reproducing. No current loader inspection, server start, live driver test, new installation, model call or paid spending occurred. Prior smoke observations were not relabeled as new runs. No application code changed.

The retained 16.15 CVE disposition remains unresolved. Native and optional LLVM licensing, notices and advisory closure remain open. The candidate remains unqualified, RG-P0-DEPS remains blocked, and RG-GATE-IMPLEMENT remains closed. No OpenSpec checkbox changed.

The next bounded task is restoring and verifying exact locked Python artifacts, then implementing explicit candidate-profile support with failing provenance/identity tests first. The reviewed contract supplies its acceptance matrix. Full candidate execution must wait for those prerequisites and the affected review and regression checks. Local results remain development evidence, not reference benchmarks.
