# Retained secret-scan finding triage

Task RG-P0-SECRET-TRIAGE-02 reviewed eight worktree findings and three local-history findings. All 11 occurrences are verified false positives. No real secret or unresolved finding was identified among these reported entries. The history entries duplicate three worktree findings, with committed blobs independently verified.

| Finding group | Worktree | History | Verification |
|---|---:|---:|---|
| Planning document SHA-256 | 1 | 1 | Manifest value matches the actual isolation/secrets ADR, including the subject blob at the reported commit. |
| Advisory artifact SHA-256 | 1 | 1 | Manifest value matches the retained FastAPI advisory JSON, including its committed blob. |
| DSPy source SHA-256 entries | 5 | 0 | Each matches its member in the exact DSPy 3.5.0 wheel and the installed source. Wheel identity also matches the source manifest. |
| PyJWT documentation example | 1 | 1 | Offline HMAC-SHA256 verifies the token using the key literal in the public encode example. Its decoded payload matches that example. The same example appears in the exact published PyJWT 2.15.1 wheel metadata. Historical bytes were independently checked. |

The Git scan used --log-opts=--all. Its retained log reports two commits and exit 1 because three candidates were found. This covers available local refs. No remote history was fetched.

report.json contains the worktree findings and evidence. history-report.json contains committed-blob evidence. Both omit candidate values, token contents and example signing keys. No rules were suppressed and no scanner configuration or repository files changed.

Verification commands, both exit 0:

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 python3 -I -B triage.py
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 python3 -I -B triage_history.py
```

These results classify the supplied findings. They do not claim that the repository or unscanned remote history contains no secrets. No new broad scan or network request was performed.
