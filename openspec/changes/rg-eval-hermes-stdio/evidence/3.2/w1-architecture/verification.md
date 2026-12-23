# Task 3.2 W1 architecture review

**Outcome.** The [decision](decision.md) rules out the measured Windows environment and identifies the admission conditions for a replacement. The [test proposal](admission.md) records eight synthetic cases. They have not been implemented or run. No Windows or Linux runtime is qualified by this review.

## Recovery

Git base `c088e43`. Preserved the earlier archive move and spec sync, prior untracked diagnostics and approved planning artifacts. Checked the [154-entry checkpoint](../w1-measurement/inputs.sha256) at `db120fab5ef6ac306b2ced1d568235a89cf4402b513d79d27b390f9d0deaae90`. Reconstructed the 143, 135, 129, 120, 109, 98, 88, 69 and 51 input sets and checked 42 archived files. The live planning aggregate with approved tick normalization matched `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a`. The original seven files matched after disposable reversal. Stage 1B matched `2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab`.

## Review findings and disposition

- Independent security review identified the home enumeration and privilege spelling gaps. Added explicit refusal cases for each, plus strict success-stage, provenance and replay requirements. These are pending engineering work. Neither gap invalidates the observed refusal.
- Independent architecture review traced the direct client, Node and Git process chain. Kept W1 single-process jobs confined to inert roles. Required a separate proof of descendant isolation and Windows wakeups before T. Added a hold through policy readback, same-guest checks, and a separate post-disposal evidence decision.
- The lead checked the actual lookup, controls, measurement, host validator and baseline. A typed failure report can pass structural validation. It cannot clear the baseline. No record from a disposed guest conveys new execution authority.

## Checks

Used the cached OpenSpec 2.4.1 CLI offline with telemetry disabled. The equivalent commands from the repository root are below.

~~~text
openspec status --change rg-eval-hermes-stdio --json
openspec instructions apply --change rg-eval-hermes-stdio --json
openspec validate rg-eval-hermes-stdio --strict
openspec validate --all --strict
git -c core.autocrlf=false diff --check
~~~

Spec-driven, ready, 7/9 complete. The change passed strict validation. The tree passed 28/28. Git whitespace checks passed with a pre-existing line-ending warning on the synced main spec. Verified new local links, byte hashes and task holds. No code, approved plan or runtime changed. No unit, coverage or live tests ran in this evidence-only review. Prior test results remain historical.

The [checkpoint](inputs.sha256) adds the prior manifest, prior handoff and five local evidence files including the [decision trail](decisions.tsv) to the 154 inputs. The 161 rows are sorted by repository-relative forward-slash name. Each row contains lowercase SHA-256 of raw bytes, two spaces, name and LF. Hash all rows including the final LF. The next authorization prompt stays outside the manifest.
