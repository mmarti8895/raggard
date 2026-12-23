# Minimum next approval for W1

The execution budget is spent. [Both runs](verification.md) ended with no guest remaining. Returning from desktop activation did not prove the guest was logged in. The next run needs a bounded signal of an active login. The following is a proposal only.

```text
$poteto-mode
$openspec-apply-change rg-eval-hermes-stdio

Read C:/Users/mmart/Documents/Raggard-OpenSpec-Poteto.md.
Execute E then D only for Task 3.2 W1 logon readiness and read-only inventory.
Preserve the current evidence. Verify the planning aggregate
76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a
and Stage 1B proposal aggregate
2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab.
Check the separately confirmed stage-1b-run/inputs.sha256 digest, all raw
entries and prior checkpoints. Stop on drift.

I authorize a new W1 diagnostic budget of one disconnected Windows
Sandbox, no retry. Use the same guest exclusions, dedicated mappings
and tracked-ID cleanup. I authorize one narrow readiness signal from
a Sandbox LogonCommand under the disposable interactive account only.
It may write one bounded, per-run readiness marker to the empty report
mapping. Never use SYSTEM. Treat the marker only as a scheduling signal.
Test stale, spoofed, oversized and missing markers and reject links or
extra files. Independently verify the real ExistingLogin token and guest
controls. Run the read-only inventory once via ExistingLogin only after
the signal. Do not relax the 20 s startup, 10 s command or 5 s cleanup
bounds. Verify disposal externally even if the supervisor fails.

Use test-first implementation in nexus/tests and a new sibling evidence
directory. Require 100% changed-code unit coverage, independent native
security, architecture and regression review before guest use, eligible
offline regressions and strict OpenSpec validation. Do not change
guest policy or users in this diagnostic. No WSL run, network probes,
downloads, installations, host changes, grants, profiles, models,
Hermes, 3.3, archive, commit, push, merge, deploy or publication.
Keep 3.2 and 3.3 unchecked. Report actual results and minimum next scope.
```
