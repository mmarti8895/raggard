# W1 offline investigation | Partial checkpoint

Task 3.2 remains blocked. The [assessment](assessment.md) covers the approved launch gates and the limits of the evidence. The [counts](observations.json) contain only status codes and bounded counts. No guest or host inventory, WSL, network probe, WFP export, model, profile, grant or installation was used. Task 3.3 was not started.

## Recovery and scope

The [prior handoff](../w1-controls/next-approval.md) matches this offline scope. Verified the confirmed [manifest](../w1-controls/inputs.sha256) and all 120 raw entries before edits. Recomputed the 109, 98, 88, 69 and 51 entry sets, the seven-entry Stage 1B packet and reviewed proposal, and the live seven-file planning record with only task ticks normalized. A reverse check and reversal in a disposable copy restored the original plan. Prior historical differences remained within the previously reconciled set. The 42 archived evidence-journey files matched their pre-move digest. Resolved historical references against the 2026-12-21 archive without rewriting the archive or approved files.

The checkout retained the previously recorded Git base, archive relocation, main specification sync and prior diagnostic files. OpenSpec 2.4.1 reported spec-driven, seven of nine tasks complete. The first unverified criterion is Windows W1 inventory acceptance before role isolation, prerequisite to the Task 3.2 turn matrix for FR-08, FR-09 and SCN-07. No production credit.

## Behavioral evidence

1. Replayed the prior 174-byte report using synthetic quota-only privilege metadata and one unexpected home. The unchanged collector reproduced the complete report, including codes 4 and 2 with zero export attempts. The single synthetic entry is an example. The actual historical count remains unknown.
2. A count-only stub failed five of six tests. The sixth initially allowed a missing status. Requiring explicit status values produced six assertion failures. The classifier then passed all six.
3. Independent security review reproduced a false empty result and an over-limit count using shadowed array dimensions. Three new tests failed on shadowed length, long length and rank. Reading the underlying array shape fixed all three. A fresh security reviewer repeated the final nine tests and measured all 31 helper commands covered.
4. The twelve synthetic combinations exercised both required privileges present or primary assignment missing, crossed with empty, ordinary, flagged, reparse, invalid and oversized vectors. Eleven combinations stopped at controls. Only the fully passing input reached the simulated export callback. The callback never calls a native tool. The existing homes check still receives the raw synthetic length. No category or zeroed bucket can clear that check.
5. A separate sweep of integer masks 0 through 2047 checked expectations independent of the implementation. One ordinary, three flagged, four reparse and 2040 unknown. All nonempty cases blocked. No profile information was inspected. Architecture review agreed that no change to launch authorization follows. Independent regression review confirmed the original six cases and matrix before the security correction.

## Repeat offline

Use Windows PowerShell 5.1 with the existing Pester 3.4.0 from the repository root.

~~~powershell
$r = Invoke-Pester -Script ./nexus/tests/W1Homes.Tests.ps1 -CodeCoverage ./nexus/tests/W1Homes.ps1 -PassThru -Quiet
if ($r.PassedCount -ne 9 -or $r.CodeCoverage.NumberOfCommandsAnalyzed -ne 31 -or $r.CodeCoverage.NumberOfCommandsMissed) { throw 'coverage' }
~~~

For the independent synthetic sweep, run the following in the same shell.

~~~powershell
$ErrorActionPreference='Stop'
. ./nexus/tests/W1Homes.ps1
$counts=@(0,0,0,0)
foreach ($n in 0..2047) {
    $observed=Measure-W1UnexpectedHome -Entries @($n)
    $slot=3
    if ($n -eq 16) { $slot=0 }
    if ($n -in 18,20,22) { $slot=1 }
    if ($n -in 1040,1042,1044,1046) { $slot=2 }
    $expected=@(0,0,0,0)
    $expected[$slot]=1
    $code=if ($slot -eq 3) {3} else {2}
    if ($observed.status -ne $code -or $observed.overflow -ne 0 -or (@($observed.ordinary,$observed.flagged,$observed.reparse,$observed.unknown) -join '') -ne ($expected -join '')) {exit 1}
    $counts[$slot]++
}
'checked=2048 ordinary,flagged,reparse,unknown='+($counts -join ',')
~~~

Final checks passed 128 tests. The 9 new cases covered 31/31 executable helper commands. Pester measures command coverage. Existing regression totals were 5 controls and 14 WFP Pester cases, 6 Python WFP, 24 logon and control report, 16 Windows isolation, 13 discovery helper, 6 cache exclusion, 19 Node MCP and evidence journey, and 16 governance tests. Existing helper coverage remained 59/59 and 105/105 PowerShell commands, 94/94 and 309/309 Python statements with 38/38 and 70/70 branches. The existing Windows management tests use doubles.

Ruff lint and format checks and mypy passed for eight Python files. Nexus lint and formatting passed. The repository checker verified 178 requirements and 67 tasks. Strict change and whole-tree validation passed, 28 items total. Git whitespace checks passed. No public interfaces changed. No live verification or broader suites requiring prohibited actions were eligible.

## Checkpoint

The [new manifest](inputs.sha256) extends the 120 raw inputs with the previous manifest and handoff, two new test files and five evidence files. Entries use raw SHA-256, two spaces and repository-relative forward-slash names sorted by name. Hash all manifest bytes including the final LF. The next approval text is outside the manifest. The [decision trail](decisions.tsv) records the scope and findings.
