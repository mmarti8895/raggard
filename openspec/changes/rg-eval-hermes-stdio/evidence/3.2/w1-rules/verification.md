# W1 read-only inventory | Partial checkpoint

**Task 3.2 remains blocked at guest controls.** One authorized launch, one interactive inventory, zero retries. Task 3.3 remains untouched. The [validated observations](observations.json) retain the token check. The specific failing control and the earlier rules failure remain unresolved.

## E · Recovery

Same Git base as [logon readiness](../w1-logon/verification.md). Preserved unrelated work and prior evidence. Checked the separately confirmed [98-entry manifest](../w1-logon/inputs.sha256) against its approved digest and every raw file before editing and again before launch. Verified the earlier 51, 69, 7 and 88 entry sets. Matched the reviewed amendment, the seven-file [live planning record](../prerequisites/candidate.sha256) with only task ticks normalized and the [Stage 1B review](../stage-1b/review.sha256). Reversing the patch in a temporary copy reproduced the original seven-file review. Removed the copy. OpenSpec reported 7 of 9 complete. The [approved diagnostic](../w1-logon/next-approval.md) covers read-only W1 only.

## D · What changed and why

The prior reader returned the same generic rules failure for missing state and malformed input on the offline Windows PowerShell surface. That proves information loss. The old result cannot identify which condition occurred. The [pre-use plan](review.md) keeps the existing marker and scheduling helpers intact. This time **all prerequisite controls must pass before export**. Previously the final control decision followed rules collection, so reaching rules previously does not establish that controls passed.

The guest helper preserves validated identity, then validated controls and privilege flags. Subsequent stops distinguish native exit, expected regular file, bounded parsing, eight unique required layers, nonempty filter selection and count validation. File details 1 through 4 mean missing, unsafe entry, size outside bounds and unexpected added suffix. XML detail 1 means parser rejection. Detail 0 gives no more information. The reader caps bytes and characters at 32 MiB and 33,554,432 characters respectively, prohibits DTDs and disables external resolution. The host rejects unexpected or duplicate fields, non-ASCII input, invalid types, oversized records and impossible stage combinations. A well-formed failure record still fails inventory. Even successful counts require the existing baseline decision.

## Test evidence and independent review

- The initial 12 PowerShell cases failed against a generic failure result. After correcting synthetic file reuse the 12 passed. Two additional cases failed for ambiguous actions and sections before stricter checks made all 14 pass. Synthetic successful inventory reached eight layers and two filters. The compact operator form also passed offline.
- A permissive host decoder failed six test methods with 36 failures including 35 missed rejections. The strict validator passed all six. Operator simulations exercised success, incomplete inventory, baseline refusal and supervisor failure with disposal.
- Independent native security, architecture and regression reviews cleared this limited diagnostic before use. Retained the partial frame before baseline refusal and required the existing gates. Unexpected native schemas may stop parsing. Unknown flags or unobserved policy classes cannot establish endpoint enforcement. No policy decision follows from these counts.
- Post-run synthetic substitution reproduced the same controls stop for 12 single faults across mapping, challenge, network inventory, homes and platform checks. A passing control vector with a simulated successful export reached the deliberately absent file. No live cause can be inferred from this experiment.

## Single guest observation

The disconnected configuration retained the reviewed exclusions, dedicated mappings and a single interactive logon scheduling marker. The real ExistingLogin check verified a local interactive non-system administrator token and shell identity independently of that marker. The 139-byte report passed the strict schema. The inventory supervisor returned incomplete. No export ran. Privilege and policy fields carry initial values only. No inference about rights, missing state, routes, isolation or filter counts is justified.

| Measurement | Actual seconds | Limit seconds |
| --- | ---: | ---: |
| Owned guest observed | 1.968 | within startup |
| Desktop observed | 2.671 | within startup |
| Marker accepted and command dispatched | 9.671 | within startup |
| Command | 4.735 | 10 |
| Startup including command | 14.406 | 20 |
| Guest absent from management inventory | 1.594 | within cleanup |
| Cleanup including staging | 1.610 | 5 |

The parent checked the tracked guest independently of the supervisor. A separate check confirmed zero guests and zero leftover staging directories. No retry, policy or user change, network probe, WSL, grant, profile, model or Hermes activity. No guest data beyond safe counts and status codes retained.

## Offline reproduction

Use Windows PowerShell 5.1 with existing Pester 3.4.0 and the repository Python environment from the root. The scripts below exercise synthetic cases only.

~~~powershell
$r = Invoke-Pester -Script ./nexus/tests/WfpDiagnostic.Tests.ps1 -CodeCoverage ./nexus/tests/WfpDiagnostic.ps1 -PassThru -Quiet
if ($r.PassedCount -ne 14 -or $r.CodeCoverage.NumberOfCommandsAnalyzed -ne 105 -or $r.CodeCoverage.NumberOfCommandsMissed) { throw 'coverage' }
python -I -B -m coverage run --branch -m unittest discover -s nexus/tests -p test_wfp_report.py
python -I -B -m coverage report --include='*wfp_report.py' --fail-under=100 -m
~~~

Final offline verification passed 20 new and 88 regression tests. Pester covered 105/105 helper commands. Python covered 94/94 statements and 38/38 branches including tests. These measurements cover the checked-in diagnostics. They do not measure guest execution or transient operator commands.

| Additional verification | Result |
| --- | --- |
| Python unittest discovery for logon, Windows isolation and discovery helpers | 18 + 16 + 13 passed, logon helpers 226 statements and 40 branches covered |
| Cache exclusion and governance unit tests | 6 + 16 passed |
| Node MCP and evidence journey tests | 19 passed, none skipped |
| Ruff check, format check and mypy on six Python files, Nexus lint and formatting | Passed |
| Repository sandbox governance checker | 178 requirements and 67 tasks passed |
| Offline OpenSpec 2.4.1 strict change and strict all | Passed, 29/29 total |
| Git diff whitespace check | Passed |

No public interface or production behavior changed. Wider integration runs requiring excluded resources were outside this diagnostic.

## Remaining decision

The [checkpoint](inputs.sha256) extends the prior raw set with its manifest and handoff, four test files and five evidence files. Verify each raw SHA-256 entry relative to the repository root and hash the manifest bytes including final LF. The next approval text is outside the manifest.

The smallest next scope is to subdivide the controls result offline, distinguish read failures from rejected values, and preserve successful subchecks. Require fresh independent review before any separately authorized guest run. Do not bypass a failing control to reach export. Native export through counts, baseline acceptance and endpoint isolation remain unverified.
