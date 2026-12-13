# Independent verification

Native reviewer `pg_lifecycle_review` found no concrete blocker within the unchanged 13-case lifecycle and classification scope. It ran 12 pure observation-oracle tests successfully without starting a database or importing candidate dependencies. Its documentation finding was resolved by the worker's explicit-profile README update. This review excluded the then-changing trusted-interpreter implementation.

Fresh native security reviewer `adversarial` reviewed the frozen implementation with the installed gstack checklist. Its final verdict was **BLOCKED**, with one critical finding at confidence 9/10. No finding was waived.

## Critical native-loader finding

The candidate launch instructions supply `LD_LIBRARY_PATH` pointing at the mutable candidate native tree before the host Python interpreter starts. `verify_profile` requires that value and only then calls native provenance verification. The host ELF binary depends on `libm.so.6`, `libz.so.1`, `libexpat.so.1` and `libc.so.6`, without RPATH/RUNPATH entries. An extra runtime soname in the candidate directory is therefore eligible for loading before Python can reject it as an extra member.

This is code-traced reachability. No payload reproduction was executed. It concerns prior mutation of candidate inputs, not a concurrent same-user race or modification of the trusted interpreter. The lead independently retained `readelf -d /usr/bin/python3.12` output in [host-dynamic-section.txt](trusted-entry/host-dynamic-section.txt).

The reviewed README had SHA-256 `84a9ed466a4e26f0baf8fe23e8736edeb6c5741afa46e80b75004e8ddf4ead1e`; its candidate loader settings were at lines 16, 33 and 63. The lead subsequently added an explicit execution-blocked notice. The command bodies remain diagnostic evidence. `qualify.py` lines 468–470 require the candidate loader environment before calling `verify_candidate_artifacts`; native extra-member rejection is at line 385.

## Verified narrower mitigation

The reviewer confirmed parent, supervised child and interruption command construction enforce `/usr/bin/python3.12 -I -B -S`. Both package-activation callers verify provenance first. All four frozen source hashes matched. Eight targeted tests passed in 14.980 seconds, covering interpreter/flag rejection, interruption ordering, forged child manifests, path-only activation and copied synthetic startup overrides.

The worker's broader final run passed 25 candidate tests and 13 observation oracles. The reviewer inspected the earlier red/green receipts; its eight targeted tests are a separate observation, not a rerun of those complete suites.

The reviewer reported that its read-only gstack precision check accepted the blocker. No full gstack runtime workflow or saved review credit is claimed. No database, driver import, candidate-environment interpreter, payload, external service or live signal test was executed during this review.

## Required next step

The [clean-loader proposal](NATIVE-LOADER-PROPOSAL.md) records the proposed correction. Live candidate and signal runs remain blocked until the concrete contract/entry revision, its behavioral tests and independent review resolve this finding. Broader dependency, namespace, authorization and sandbox acceptance remain separate.
