# W1 control diagnostics | Partial checkpoint

**Blocked at controls.** The authorized interactive guest returned two independently observed rejections. No WFP export was attempted. No retry is authorized. Task 3.2 (FR-08, FR-09 and SCN-07) and its dependent Task 3.3 stay unchecked. The live turn matrix has no new evidence.

## Recovery

Rechecked the [previous checkpoint](../w1-rules/inputs.sha256) before edits and immediately before dispatch. All 109 files matched the confirmed digest. Repeated the prior 51, 69, 7, 88 and 98 entry checks. Older superseded bytes were confined to the previously documented Stage 1 set. Recomputed the [seven-file aggregate](../prerequisites/candidate.sha256) with task ticks normalized and the [Stage 1B proposal aggregate](../stage-1b/review.sha256). Disposable reversal recovered the original seven approved planning files. No live plan edits.

The Git base advanced to c088e43. The 42 archived evidence-journey files matched the pre-move aggregate over sorted uppercase digest, two spaces and relative name rows joined by LF without a final LF. Historical references resolve against that archive. Left the archive move and main spec sync untouched. OpenSpec 2.4.1 reported spec-driven, ready, seven of nine tasks complete. The first unmet prerequisite is W1 inventory acceptance under the [proposal](../stage-1b/proposal.md).

## Real result

See the [sanitized observations](observations.json) and [operator procedure and code table](commands.md). One tracked disconnected guest, one interactive marker, one ExistingLogin dispatch and zero retries. No SYSTEM, host changes, policy changes, users created, network probes, WSL, grants, model or profile activity. The inventory returned incomplete (exit 2). The outer observer completed its disposal checks.

| Position | Code | Conclusion |
| --- | --- | --- |
| 3 | 4 | The interactive privilege inventory lacked primary-token assignment. Quota adjustment was present. |
| 7 | 2 | The number of home directories outside the approved set was positive. No names, exact count, origin or contents were retained. |
| Other ten | 1 | Mapping denial, challenge, interfaces, routes, occupancy, input count, build, both services and library file checks passed. |

The identity check succeeded independently of scheduling. No inspection failed. The initial rights fields stay unset at stage controls. The privilege result comes from the separate check vector. Immediate controls rejection prevented native export, XML parsing, layer and filter checks and baseline acceptance. A file presence check gives no proof of library functionality. Interface screening gives no proof of endpoint enforcement. These findings describe this guest only. They do not diagnose the earlier rules failure retroactively.

| Clock | Observed ms | Limit ms |
| --- | ---: | ---: |
| Guest ownership | 1922 | within startup |
| Desktop | 2656 | within startup |
| Marker and dispatch | 9891 | within startup |
| Command | 5890 | 10000 |
| Startup including command | 15781 | 20000 |
| Tracked guest absent | 1641 | within cleanup |
| Cleanup including staging | 1656 | 5000 |

The parent rechecked marker and directory identities and read the bounded report after guest disposal. A separate outer observer checked the exact tracked guest, full guest count and staging directory count. All three returned zero. No fallback disposal was needed.

## Verification

- Reproduced the prior generic controls outcome with 12 distinct synthetic faults. One clean vector instead reached the synthetic missing-file check. The new five PowerShell cases failed against generic reporting, including an empty vector where 12 codes were required. The unvalidated Python baseline missed 26 rejections across six tests.
- All 11 new tests passed after implementation. PowerShell exercised 12 positions with rejected values, exceptions, null, empty and multiple outputs, simultaneous faults, invalid identity and export suppression. The compact guest command parsed in Windows PowerShell. Synthetic readers confirmed one permitted export and zero additional exports after simultaneous failures. A post-run replay with a quota-only privilege set and a synthetic unexpected home reproduced the entire saved frame with zero exports. The synthetic count is not a measurement of the guest.
- The independent architecture reviewer required direct dispatch, the existing watchdog and an independent observer. Security restricted conclusions to observed inventory. Regression repeated 5 PowerShell and 6 Python tests before guest use. All three cleared the scoped diagnostic. A separate post-run reviewer reconstructed and validated the 174-byte report, codes, timing and disposal counts.
- Before and after guest use, 119 tests passed. The 108 regressions comprised 14 previous WFP PowerShell, 6 WFP Python, 18 logon, 16 Windows isolation, 13 discovery helper, 6 cache exclusion, 19 Node MCP and evidence journey, and 16 governance tests. No live discovery or network experiments were run.
- Windows PowerShell 5.1 and Pester 3.4.0 covered 59/59 new helper commands and 105/105 prior WFP helper commands. Python covered all 83 statements and 30 branches in the new validator and tests. These are unit measurements of the checked-in helpers. Transient native operator commands and live Windows internals are outside those denominators.
- Ruff lint, format and mypy passed on eight Python files. Nexus lint and formatting passed. The repository checker passed 178 requirements and 67 tasks. Strict validation passed for the change and all 28 items. Git whitespace checks passed. No production, public API or UI changes. Wider parity, browser and live integration checks require excluded activities.

## Offline reproduction

Use Windows PowerShell with the existing environment. Direct coverage output to a fresh temporary location. These commands run synthetic tests only.

~~~powershell
$r = Invoke-Pester -Script ./nexus/tests/W1Controls.Tests.ps1 -CodeCoverage ./nexus/tests/W1Controls.ps1 -PassThru -Quiet
if ($r.PassedCount -ne 5 -or $r.CodeCoverage.NumberOfCommandsAnalyzed -ne 59 -or $r.CodeCoverage.NumberOfCommandsMissed) { throw 'coverage' }
python -I -B -m coverage run --branch -m unittest discover -s nexus/tests -p test_w1_control_report.py
python -I -B -m coverage report --include='*w1_control_report.py' --fail-under=100 -m
python -I -B scripts/sandbox.py
~~~

The [new manifest](inputs.sha256) extends 109 inputs with the previous manifest and handoff, four new test files and five evidence files. Each line contains the lowercase SHA-256 of raw bytes, two spaces and the repository-relative name with forward slashes. Sort by name and hash the entire LF-terminated manifest. The next approval prompt stays outside it.

## Next boundary

Review a compliant launch mechanism under the unchanged token constraints and a bounded classification of unexpected entries. Do not add a directory exception or grant a missing privilege. The next scope should remain offline until both prerequisites have a reviewable disposition. No user, policy, launch or guest authorization carries forward.
