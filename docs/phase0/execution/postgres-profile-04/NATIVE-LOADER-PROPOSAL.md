# Proposed clean-loader bootstrap

Status: proposed. No bootstrap implementation or revised execution approval is claimed. The current candidate commands remain blocked.

The trusted-system-interpreter change prevents candidate Python startup configuration from running before package verification through the supported entry. It does not protect the interpreter's own dynamic loading while the launcher supplies a candidate-controlled `LD_LIBRARY_PATH`.

## Proposed execution order

1. Start the pinned host interpreter with `-I -B -S` and a clean native-loader environment. The documented command must not introduce candidate paths through `LD_LIBRARY_PATH`, `LD_PRELOAD`, `LD_AUDIT` or equivalent startup controls before this boundary.
2. Verify the pinned manifest, host identity, native archives/tree, Python environment and wheels before activating candidate packages or constructing a candidate-aware process environment.
3. Construct any required native-loader environment only from verified profile data. If a second process is required for libpq discovery, the trusted bootstrap owns that launch. It must never accept an unchecked manifest, directory or interpreter as a bypass.
4. Apply the same bootstrap to supervised children and the interruption harness. Retain exact mapped-libpq and server identity checks, finite limits and owned cleanup.

The concrete manifest/contract revision must define both stages and their supported entry paths before implementation. An internal stage cannot become a documented alternate path that skips verification. The host interpreter, standard library, launcher code and clean host loading environment remain trusted. Same-user concurrent mutation is still outside the stated snapshot guarantee; this change must not claim to solve it.

## Required verification

The failing-before case must show that a supported launch does not currently enforce provenance before dynamic-loader selection. A corrected negative case must reject an extra native runtime soname before candidate bytes execute, with a valid exact-tree positive control. Use bounded synthetic fixtures and retain actual observations. Static reachability and an unexecuted test plan cannot be reported as a successful exploit or prevention test.

Re-run the candidate input/entry regressions, all 13 driver/pool classifications and both signal cleanup checks after independent review. Historical regression inputs must be restored before their six blocked provenance tests can be credited. Existing expected classifications and resource limits must not be relaxed.

This proposal does not change approved product requirements, select new package versions, clear the old 16.15 finding, certify a sandbox or promote a production baseline.
