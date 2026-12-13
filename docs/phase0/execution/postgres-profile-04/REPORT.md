# PostgreSQL profile and trusted-entry continuation

OpenSpec `rg-p0-deps` uses the spec-driven schema and remains **4/17 complete**. No checklist item completed in this continuation. RG-P0-PG-PROFILE-04 is blocked by an independently identified native-loader startup boundary.

## Implemented and verified work

The session inherited the approved alias revision, exclusive alias receipt, runner design and partial profile implementation. It preserved that work. A single native worker owned the runner, tests, interruption harness and README. The lead integrated evidence and independent review.

The candidate profile now uses the snapshot-pinned host interpreter rather than launching through the candidate environment's `bin/python` link. It requires `-I -B -S`, rejects environment startup overrides and verifies candidate files before appending the site-packages path. Child command construction and the interruption harness use the same entry checks. The interruption harness checks provenance before creating evidence or spawning its child.

Historical digest pins and the 13 expected behavioral classifications remain unchanged. The scope of this correction is candidate Python startup. It does not certify host standard-library integrity, prevent concurrent mutation by the same operating-system user or provide a sandbox.

## Actual verification

| Check | Observed result | Evidence |
|---|---|---|
| Failing-before candidate tests | 22 tests; 10 failures and 1 error | [red.log](trusted-entry/red.log), retained pre-fix source and hashes |
| Final candidate regressions | PASS, 25 tests | [green.log](trusted-entry/green.log) |
| Observation-oracle regressions | PASS, 13 tests | [observation-oracles-green.log](trusted-entry/observation-oracles-green.log) |
| Full historical suite | 13 tests passed; 6 provenance cases errored because historical native/Python inputs are missing | [oracles.log](trusted-entry/oracles.log) |
| Independent lifecycle review | No concrete scoped blocker; 12 pure oracle tests passed | [review](independent-review.md) |
| Independent security review | BLOCKED, one critical startup-loader finding; eight targeted tests passed | [review](independent-review.md) |
| Live 13-case PostgreSQL run | BLOCKED, not started in this continuation | Security finding must be resolved first |
| SIGTERM and SIGINT live runs | BLOCKED, not started in this continuation | Security finding must be resolved first |

[Verification metadata](trusted-entry/verification.json) records commands and boundaries. Syntax and whitespace checks passed. OpenSpec and planning checks validate task records only; their logs do not establish runtime acceptance.

## Why execution stopped

The documented commands set the candidate native directory in `LD_LIBRARY_PATH` before starting the host interpreter. ELF dependency inspection confirms that an added library with a host-runtime soname could be selected before Python reaches its extra-member check. This is a statically traced ordering defect, not an observed payload execution. It is not covered by the exclusion for concurrent mutation.

The lead stopped live qualification and marked the README commands blocked. The [proposed clean-loader bootstrap](NATIVE-LOADER-PROPOSAL.md) starts from trusted native loading, verifies candidate inputs and only then constructs candidate-aware environments. It needs a concrete contract revision and behavioral verification before use. The pause follows the owner's OpenSpec design-issue rule and the repository's security invariant.

Pstack Model the Domain guided reuse of the frozen profile/input records. Test Behavior, Not Implementation guided failing startup cases with valid controls. Prove It Works kept the Python test results distinct from unresolved native startup safety and unexecuted database runs.

## Recovery

Start with this report, the independent critical finding and the clean-loader proposal. Preserve the source/test receipts and original manifests. Do not run the retained candidate command bodies while the blocker is open. After the bootstrap revision passes review, run candidate provenance/entry regressions, the 13 live classifications and both interruption cases. Restore exact historical inputs before crediting their blocked tests. Namespace closure still requires its separate environment and owned-socket adaptation.

No production code, package version or acceptance threshold changed. No provider call, paid evaluation, push, merge, deployment or publication occurred. The old 16.15 disposition and all broader dependency/phase gates remain open.
