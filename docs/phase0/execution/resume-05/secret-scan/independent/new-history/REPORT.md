# New-commit and retained-live-evidence secret triage

Task `RG-P0-SECRET-TRIAGE-05-NEW-HISTORY` independently classified **19 additional committed occurrences as verified false positives: zero real credentials and zero unresolved findings**. They consist of ten DSPy source-member SHA-256 entries and nine repository artifact SHA-256 entries.

The supplied redacted scan covers exactly one local commit, `4e725ba1c66f5a74ae130f4824e75618d2efc582..8037ca71f1037986d15f3457a653ba58e91eecdd`. Gitleaks returned exit 1 with 19 candidates. Each candidate was read using its exact committed blob. Each referenced artifact was rehashed, using same-commit subjects or the explicit earlier commit named by the historical head-change receipt. DSPy candidates were compared against the exact retained wheel members and installed source; the wheel identity matches the committed manifests.

All 19 candidate files match bytes independently classified in the prior pass. That prior evidence is linked by source hash, location and line in `report.json`; no earlier finding set was rescanned or reclassified. The candidate digest fields also remain unchanged in current files. Eighteen candidate blobs still match their whole current files. The remaining head-change receipt has only an appended `subsequent_observations` field; its committed candidate and referenced historical source remain verified.

| Additional directory scan | Files | Candidates | Exit |
|---|---:|---:|---:|
| `dependency-review/retained-live-evidence` | 64 | 0 | 0 |
| `cache-review/retained-live-evidence` | 6 | 0 | 0 |

Both directory scans used Gitleaks with `--redact=100 --no-banner --report-format json`. Their exact commands, results and input hashes are retained in `dependency-live-run.json` and `cache-live-run.json`. All 70 files match the hashes and byte counts in `docs/phase0/execution/resume-05/review-live-evidence-retention.json`.

The final verification command completed with exit 0:

```sh
env -i PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 python3 -I -B /tmp/raggard-resume-05/secret-triage/new-history/verify_new_history.py
```

An initial probe exited 1 on an overbroad whole-current-file equality assertion after successfully verifying all 19 committed digests and all 70 retention bindings. `initial-verification-run.json` records that result. The final probe preserves the observed whole-file difference and separately verifies the unchanged candidate JSON fields. No historical digest check was removed or relaxed.

The prior pass classified 57 occurrences. This follow-up adds 19 committed occurrences and zero new directory candidates, bringing the recorded total to **76 classified occurrences across passes**, all verified false positives. These counts include repeated occurrences of the same artifacts; they are not counts of distinct values or credentials.

Only temporary probes and reports were written. No main-tree file, scanner rule or configuration was changed. There was no browser, auth-registry, transcript, network or provider access. The scope is the named commit range and two evidence directories, together with the separately retained prior coverage. It does not establish universal secret absence or coverage of unscanned files and remote-only history.

The lead should retain this report, `report.json`, the probe, scanner receipts and `verification.json` in the final audit. No unresolved finding blocks this bounded triage handoff.
