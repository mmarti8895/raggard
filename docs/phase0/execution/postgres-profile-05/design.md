# Clean-loader design decision

The owner accepted the profile04 native-loader correction with "revision looks good". Two native specialists independently favored a single clean Python process. A separate read-only architect compared that design with verified re-execution. The judge scored single-process loading 23/25 and re-execution 16/25 across clean startup, bypass resistance, identity, lifecycle simplicity and testability.

## Selected structure

Keep frozen Profile and ProfileInputs. Add a small frozen VerifiedProfile that carries inputs and provenance. The shared verification boundary creates it. Candidate activation and native-environment construction consume verified state. Historical verify_inputs and its exact pins stay unchanged.

Start the pinned host Python with -I -B -S through a clean trusted launcher. Reject loader controls at candidate verification. Authenticate manifest, host identity, native archives and every tree member, wheels and Python environment before candidate loading or path activation. Preflight stops here.

Load the verified absolute libpq.so.5.16 and retain its handle. Prefer default RTLD_LOCAL unless observed behavior requires broader visibility. Temporarily expose the verified library path for unmodified ctypes discovery during psycopg import, then restore the clean environment. Verify package identity, libpq version and exact mapped path. The temporary environment change does not change the running dynamic loader's startup search configuration.

Every Python child and interruption harness starts clean and repeats the same verification. Construct native-command and fallback-cleanup environments from verified data. Keep all existing limits and lifecycle observations.

## Alternatives and grafts

Verified re-execution adds a second interpreter entry. An internal flag or environment marker cannot establish that verification occurred. A descriptor protocol adds complexity without removing the same-user trust limitation. Reject this alternative. Graft its explicit ownership of post-verification native environments into the single-process design.

## Assumptions to test

Absolute preload must support later SONAME reuse by unmodified psycopg on this pinned host. A real positive probe must observe version160016 and only the exact candidate libpq mapping before live qualification. A negative native-soname fixture must be rejected before activation and have a positive execution control. Host interpreter, standard library, loader, launcher and host native dependency closure remain trusted. Python cannot undo execution that occurred before its entry. Concurrent same-user mutation remains excluded.

## Verification order

1. Retain a failing behavioral test against the previous source.
2. Implement the selected boundary and run candidate regressions.
3. Independently review the exact diff and test evidence.
4. Run all13 expected driver/pool observations and both interruption regressions with unchanged limits.
5. Record missing historical inputs separately from passing candidate evidence.
