# Prompt E verification for rg-eval-postgresql-authority 2.1

Review only at Git HEAD f28be323a61b50005e941f2bcc07c5a419c79f6a. The checkout contains earlier uncommitted work. No changes outside this sibling directory for this investigation. The first unverified criterion remains the protected authenticated launch in PA01. See [decision and dispositions](README.md) and [next prompt](next.md).

## Recovery

- Rehashed all 347 raw paths and the [supervisor manifest](../2.1-supervisor/inputs.sha256) at 5434566f7217a20cbcc18530807175e362c66f0d74da09db81e193b3a21a12c1 twice. Exclude only this new sibling in addition to the previous exclusions for historical set comparisons.
- Repeated the [two-file disposable reversal](../2.1-supervisor/results.md#recover-this-revision) for 327/327 and verified 299/299, 281/281, the prerequisite report, both ten-file planning records and [ten-file disposable reversal](../../../rg-eval-postgresql-source/evidence/results.md#recovery) for 219/219. Both temporary roots were removed. No reversal in the checkout.
- Original planning aggregate efe63f0a96be17047788f965912ec37f7f6018261c3b30ab2ffecb1f50ee1a78. Verified the existing [review record](../../review.sha256) using its [algorithm](../../review.md#verify-the-planning-digest). Normalize only completed task marks in memory. Preserve all raw bytes for checkpoint checks.
- [Proposed patch](proposed.patch) raw SHA-256 67fe4de639f396f30350a1428d8a32e98b7ff5950479b475585b2c49dfd4c0c6. The [resulting ten-file record](proposed.sha256) uses the same algorithm and aggregate 865bf5fc6509a3d06b3515507cb8fdbea50054bafd11ee457fbb30d496df1a69. Five changed targets, eight requirements, 26 scenarios with matching WHEN and THEN lines, eight tasks and four completed marks. Tasks 2.1 through 2.4 remain open.

## Reproduction

Set OPENSPEC_TELEMETRY=0, DO_NOT_TRACK=1 and disable npm update checks. Use the following CLI prefix with the arguments below.

~~~powershell
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec --version
~~~

1. At the repository root run list --json, status --change rg-eval-postgresql-authority --json and instructions apply --change rg-eval-postgresql-authority --json. Observed OpenSpec 2.4.1, spec-driven, four artifacts done, ready, 4/8. The CLI ready state does not override scope.
2. Run validate rg-eval-postgresql-authority --strict and validate --all --strict. Baseline and final working tree passed, 32/32. Git diff --check exited 0. Also inspect new untracked files independently.
3. Copy the entire openspec directory without links into an empty temporary root outside any Git checkout. Use the absolute patch path. In the copied change directory run git -c core.autocrlf=false apply --check followed by apply with the same configuration. Verify all ten proposed hashes and aggregate. Run both validations at the temporary project root. Observed exit 0 for both, 32/32. At the original repository root the nonmutating apply --check with --directory=openspec/changes/rg-eval-postgresql-authority also passed.
4. In the copied change directory use the same Git configuration with apply --reverse --check then apply --reverse. Require exact equality of all ten live raw files and original seal and remove the temporary root. Passed. No active edits, runtime restoration or permission changes.

The first disposable check used a Python path method unavailable in the command interpreter. Switched to an explicit Windows reparse attribute check. The next check rejected a corrupted Unicode context line in the draft. Regenerated the patch with explicit UTF-8 and repeated forward, strict and reverse checks. No Git settings changed.

## Independent review

| Native reviewer | Finding and change |
|---|---|
| Architecture | Reserve before staging, advance once inside preflight and keep an outer guard through final acknowledgment. Reconcile the 0500 root with a facts-only worker. Preserve strict two-second freshness even during disposal. Bind prior signature verification to the permit so Q needs no helper. |
| Security | Keep the one-use proof under separate credential approval. Require exclusive channel custody and no proof propagation. Persist PENDING_ACK until independent issuer reconciliation after Windows observes guardian exit. The reviewer rechecked the final patch and confirmed both corrections. |
| Regression | Keep candidate binaries inactive, independently compare measured facts and pins in the worker, preserve refusal and explicitly cover the new module. Reviewer independently verified the checkpoint, reconstructed all ten proposed hashes and confirmed the aggregate. |

No implementation, O behavioral suite, coverage, interruption test or Q run was requested or credited. No actual custody, authorization, containment, cleanup or database claim. UI, API and application tests remain unchanged. Preserve all production holds and separate owner decisions.
