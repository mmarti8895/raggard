# W1 documentation review | Verified scope

**Result.** [Decision and sources](review.md). Task 3.2 remains blocked at W1 inventory acceptance. Task 3.3 stays unchecked. No new evidence for the live turn matrix, production acceptance or deployment.

## Checkpoint recovery

- Verified the [previous manifest](../w1-offline/inputs.sha256) against the confirmed SHA-256 `c631fa5659f21dfc415f37bc8f63940788eefc1270dd514ed9bcd9002463f50f` and all 129 unique raw entries. Reconstructed the earlier 120, 109, 98, 88, 69 and 51 entry sets, the seven-entry Stage 1B packet and previous historical difference checks.
- Recomputed the [live planning aggregate](../prerequisites/candidate.sha256) as `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a` over the seven sorted relative names, byte lengths and content with task ticks normalized. Checked the reviewed patch with Git reverse check and restored the seven original hashes and aggregate in memory. No patch applied to the checkout.
- Recomputed the [Stage 1B review](../stage-1b/review.sha256) as `2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab`. Verified the prior 42-file archive aggregate. Resolved historical references against the [archived evidence](../../../../archive/2026-12-21-rg-eval-evidence-journey/evidence/results.md) without rewriting the original files.
- Git base remained c088e43. Preserved the archive relocation, earlier main spec sync and all prior diagnostic work. Git whitespace check passed with a pre-existing line-ending warning for the synced main spec.

## Independent checks

Security review required explicit custody of process, job and token handles, desktop permissions and proof of final-handle closure. Architecture review distinguished a suspended thread from job ownership and confirmed that the token-launch API explicitly accepts extended startup information. The review records why this leaves inheritance and owner-loss behavior unresolved. A separate reader found no blocking overclaim and requested explicit approval boundaries for both synthetic work and any later guest measurement. Those boundaries are now explicit.

The 20 distinct external citations in the decision point to public Microsoft Learn pages for Windows launch, token, job or identity requirements. The filtering citation covers the user and application identity fields. Operational filtering and cleanup requirements come from the existing local proposal. Only public generic documentation URLs and terms were used. No repository or guest data was sent to Microsoft Learn.

## Verification boundary

Ran the cached OpenSpec 2.4.1 CLI offline with telemetry disabled. Status and apply instructions reported spec-driven, ready, 7/9 complete. Read all four context artifacts. Strict validation of `rg-eval-hermes-stdio` and `--all` passed, 28/28 total. Checked local document links and raw bytes. No implementation, live test, inventory, guest, WSL, probe, WFP operation, configuration change, dependency install or model activity. No code or behavioral contract changed, so unit and coverage runs were outside scope.

The [new manifest](inputs.sha256) contains 135 entries. It extends 129 prior entries with the prior manifest and handoff plus this directory's decision, verification, checklist and [decision trail](decisions.tsv). Hash raw file bytes with SHA-256, then sort by repository-relative name using forward slashes. Each row contains the lowercase digest, two spaces, the name and LF. Hash the entire manifest including final LF. The next approval text remains outside the manifest.
