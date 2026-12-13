# Candidate ancestor-check optimization

Source is frozen for independent review. Only qualify.py and test_candidate.py changed in the implementation lane. Lead-owned repository documentation and earlier source changes were preserved.

One private _ArtifactReader is created inside each verify_candidate_artifacts invocation. It retains only lexical ancestor paths whose current lstat established a non-symlink directory. Every distinct ancestor through the filesystem root is checked. Each read still obtains leaf metadata, rejects nonregular/set-id/wrong-mode files, reads bytes under the unchanged bound, and verifies the expected hash. No leaf, content, inventory, archive, wheel or snapshot result is cached. The reader never enters VerifiedProfile and cannot accept caller-supplied state. Standalone checked_member and strict_bytes create fresh readers and share the same guard logic. Directory ancestors now explicitly require directory type as well as non-symlink status.

This deduplicates checks only within the existing static-snapshot threat model. It does not preserve incidental detection of concurrent mutations during one invocation and does not claim to solve that excluded race. Every later verification creates fresh state. No tree fusion or other optimization was added.

Safety regressions were added before implementation. The first baseline draft expected a symlink-specific error message at two paths, but the existing verifier correctly rejected them with directory-type errors. Those two draft assertion failures are retained in baseline-safety.log and are not security defects. The corrected five-test safety baseline passed before production changes. A new same-reader test then checks warmed state against new roots/siblings and changed leaf bytes, bound, mode and FIFO type, with a restoration positive control.

Observed results:

- Corrected pre-optimization safety baseline: five tests passed in42.186 seconds.
- Post-optimization targeted safety: six tests passed in26.414 seconds.
- Full candidate suite:37 tests passed in114.832 seconds.
- Observation oracles:13 tests passed in0.028 seconds.
- Historical full suite:19 tests ran,13 passed and six prerequisite errors remain. The exact historical native inputs and installed distribution metadata are unavailable.
- Syntax parsing, AST-preservation checks and git diff --check passed.

Raw logs and exact clean-environment commands are retained beside this report. The unchanged real driver probe reports libpq160016, Python implementation, exact expected mapping and reused SONAME handle. The unchanged four-route copied native canary passed with successful execution positive control and absent marker on rejection.

The actual failing performance baseline is profile05's recorded3-second live child setup failure. No synthetic failing security result is used as a performance baseline. Suite durations above differ in test count and host load and must not be used as a benchmark. No optimized diagnostic or live run occurred in this lane. Independent review must precede the lead's repeated bounded diagnostic and live qualification.

AST comparison confirms unchanged verify_inputs, verified_bytes, Profile, ProfileInputs, VerifiedProfile, verify_profile, activate_profile, check_suite, process, prepared_cases, pool_cases, stalled_child, qualify and main. Both security pins, registry and13 expected outcomes remain unchanged. No timeout, signal handling, cleanup behavior or classification changed.

Before source copies, corrected baseline test source, final source copies, exact source hashes and narrow diffs are retained. The original diagnostic scripts and receipts outside optimization/ remain unchanged. No installation, network request, dependency upgrade, commit or push occurred.
