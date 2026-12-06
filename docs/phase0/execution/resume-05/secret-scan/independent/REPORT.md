# Independent retained secret-finding triage

Task `RG-P0-SECRET-TRIAGE-05-INDEPENDENT` independently classified all 49 supplied occurrences and eight additional issuer-artifact occurrences. All 57 are verified false positives; no real credential or unresolved finding was identified among these entries. No scanner rule or repository configuration was changed or suppressed.

| Scope | Occurrences | Result |
|---|---:|---|
| Retained integrated-worktree findings | 30 | 30 verified false positives |
| Retained available-local-history findings | 19 | 19 verified false positives |
| Additional issuer source scan | 0 | Gitleaks exit 0 |
| Additional issuer implementation evidence | 3 | 3 verified artifact digests |
| Additional issuer review artifacts | 5 | 5 verified artifact digests |

Across the 57 occurrences, 53 are SHA-256 artifact/source digests, two are the same public PyJWT documentation example, and two are the same review correlation marker. These are occurrence counts, not counts of unique values.

## Proof

- Every digest was compared to the referenced bytes. Historical findings used `git show COMMIT:PATH`; historical subjects were verified at the same commit, including frozen review source. Historical candidate blobs also match their current file copies.
- Twenty DSPy digest occurrences match their members in the retained `dspy-3.5.0-py3-none-any.whl` and the installed candidate source. The whole wheel SHA-256 matches each source manifest.
- Both PyJWT occurrences were independently parsed and verified offline with HMAC-SHA256 against the literal public encode example. The decoded payload and algorithm match that example. The complete metadata description appears in the retained PyJWT 2.15.1 wheel; the wheel SHA-256 matches the package metadata. No token was used against any service.
- The UUID is explicitly a lead-supplied review correlation marker. Exact-byte searches of the eligible repository working files and corresponding commit found it only in the review report. It is absent from evaluator source. Source inspection confirms that runtime state, nonce and PKCE are freshly generated, callback validation uses attempt state, and credentials come from the validated protocol response; the report marker supplies none of them. Auth state, raw transcripts, agent configuration and `.git` internals were excluded.
- All 69 scanned issuer-review files and all scanned issuer implementation evidence files match their integrated main-tree copies. The integrated issuer source matches frozen SHA-256 `191a40e1ae58a4e7596cfdc54e40ec048bf4b4ab45d77f22b6472d78945dbada`.

`report.json` records each retained finding and the three issuer implementation findings with locations, source hashes and verification evidence. `issuer-review-report.json` records the five additional review findings and integrated-copy comparisons. `read-manifest.json` binds inspected bytes without storing their contents. `verification.json` binds all report and probe artifacts and records actual commands and exit statuses. Scanner reports remain fully redacted.

## Verification

Both commands completed with exit 0:

```sh
env -i PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 python3 -I -B /tmp/raggard-resume-05/secret-triage/verify.py
env -i PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 python3 -I -B /tmp/raggard-resume-05/secret-triage/verify_issuer_review.py
```

The supplied worktree and history scans exited 1 because they reported 30 and 19 candidates. The supplied history scan used `--log-opts=--all` and reported five available local commits. HEAD remained `4e725ba1c66f5a74ae130f4824e75618d2efc582`; no remote fetch was performed.

Three additional Gitleaks directory scans used `--redact=100 --no-banner --report-format json`, with exact arguments and input manifests in `issuer-source-run.json`, `issuer-evidence-run.json` and `issuer-review-run.json`. Their exit statuses were 0, 1 and 1, with 0, 3 and 5 candidates. The review scan used a 69-file snapshot excluding `gstack-state`, `__pycache__`, symlinks and transcript paths. Candidate source and reports were read only; probe scripts, snapshot and reports were written only under this temporary task directory.

## Limits and handoff

These results classify the retained findings and named additional issuer scans. They do not establish universal absence of secrets, account credential validity, or coverage of ignored files, remote-only history, user auth state or raw transcripts. Existing default scanner limitations still apply. No network, provider, browser, OAuth registry or raw-transcript access occurred. No production controls or requirements changed.

The lead should retain the report/probe/receipt artifacts, omit the redundant `issuer-review-scan-input` copy from integration, and bind this evidence into the final task audit. Additional main-tree files created after these bounded scans require their own final integration verification if included in the release claim.
