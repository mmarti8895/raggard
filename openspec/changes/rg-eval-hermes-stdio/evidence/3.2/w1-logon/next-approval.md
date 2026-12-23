# Proposed approval for one W1 inventory diagnostic

This handoff references the [sealed checkpoint](inputs.sha256) and is outside its hash set. Review [the failure](verification.md) before sending.

```text
$poteto-mode
$openspec-apply-change rg-eval-hermes-stdio

Read C:/Users/mmart/Documents/Raggard-OpenSpec-Poteto.md.
Execute E then D under all applicable contracts for Task 3.2 W1 only.

I confirm the w1-logon/inputs.sha256 checkpoint
03dbbf097edf054c8849b7b7a01ce1c0f307e3e7f399f50495d7d67da3ba394f
Verify all 98 raw entries and prior checkpoints, planning aggregate
76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a
and Stage 1B proposal aggregate
2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab.
Stop on drift. Preserve existing evidence and unrelated work.

I approve test-only W1 diagnostics in nexus/tests and a sibling
evidence directory. Isolate the prior rules failure offline first.
Separate native export, expected file presence, bounded XML loading,
layer lookup, filter selection and count validation. Keep only safe
status codes and counts. Retain separately validated identity and
control observations if a later step fails. No raw XML, identifiers,
paths or exception text in output. Do not weaken acceptance.

I authorize one new disconnected Windows Sandbox with no retry.
Keep all exclusions, dedicated mappings and external disposal checks.
Reuse the single disposable interactive LogonCommand scheduling
marker, independently verify the token and run the read-only inventory
once via ExistingLogin. Never use SYSTEM. Keep the 20 s startup,
10 s command and 5 s cleanup limits. Use test-first red/green,
100% changed-code unit coverage, independent native security,
architecture and regression review before guest use, eligible
offline regressions and strict OpenSpec checks. Record sanitized
evidence, actual limits, checkpoint and remaining prerequisites.

No policy or user changes, host changes, WSL, network probes, grants,
profiles, models, Hermes, downloads, installs, Task 3.3, archive,
commit, push, merge, deploy or publication. Keep 3.2 and 3.3 unchecked.
```
