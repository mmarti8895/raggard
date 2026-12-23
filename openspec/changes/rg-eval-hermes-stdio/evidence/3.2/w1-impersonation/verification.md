# W1 synthetic impersonation diagnostic | Partial checkpoint

**Decision.** The diagnostic distinguishes synthetic observations and has no authorization role. The actual impersonation privilege remains unmeasured. The [previous guest evidence](../w1-controls/observations.json) still fails primary assignment and unexpected homes independently. Keep Task 3.2 blocked at Windows inventory acceptance and leave 3.3 unchecked. No change to the [launch decision](../w1-learn/review.md).

## Recovery

Verified the [prior manifest](../w1-learn/inputs.sha256) against the confirmed handoff and all 135 raw inputs. Rechecked the 129, 120, 109, 98, 88, 69 and 51 entry sets, the seven-entry Stage 1B packet, the reviewed proposal and all seven live planning files with only task ticks normalized. Checked patch reversal and reconstructed the original plan in memory. Resolved moved historical references against the verified 42-file archive. Prior files and the existing spec sync remain unchanged. OpenSpec 2.4.1 reported spec-driven, ready and 7/9 complete.

## Observation contract

[Get-W1ImpersonationCode](../../../../../../nexus/tests/W1Impersonation.ps1) accepts only supplied data. The inputs are a Boolean indicating completion and a one-dimensional zero-based array of synthetic quoted privilege records. The completion flag is supplied by the test. This helper cannot detect a silently truncated list of otherwise complete records. It reads no system information.

| Code | Meaning |
| --- | --- |
| 10 | Exact target name present, including when disabled. No claim about usability. |
| 11 | Target absent from an explicitly complete, valid, nonempty vector. |
| 12 | Unreadable or incomplete result, missing completion flag or no rows. |
| 13 | Invalid shape, wrong types, ambiguous spelling, duplicate name, malformed row or bound exceeded. |

The limits of 128 rows and 1024 UTF-16 units per row bound synthetic parsing. They are test choices only. The helper checks all rows before returning presence. It ignores description and state for identity matching and rejects blank states, controls and line separators. Only a single integer leaves the helper. No change to the approved 12-position report or baseline. All unexpected homes still block regardless of attributes.

## Red, green and independent review

- Replayed the quota-only and unexpected-home refusal with the existing synthetic collector. The prior report matched and no export callback ran.
- The existing gate parser as a stand-in produced 6, 4, 6, 3 on four representative inputs. All seven new behavioral tests failed by assertion. The first implementation produced 10, 11, 12, 13 and passed seven tests.
- Security review found that blank states and Unicode separators allowed definitive answers. Strict mode also exposed the existing parser's assumption that unrelated privilege keys exist. Three new tests failed. The correction checks the bounded synthetic grammar independently, using exact field comparison and a case-insensitive duplicate set. The historical parser and strict-mode settings remain unchanged. Its strict-mode limitation remains outside this diagnostic.
- Fresh security review passed 16 synthetic checks. Fresh regression review repeated all ten tests, including the three corrections, with 28/28 helper commands covered and no skips. This is Pester command coverage of the new helper.
- The [matrix](../../../../../../nexus/tests/W1Impersonation.Tests.ps1) crossed four observation codes with both earlier failures, each alone and a clean control. All 16 serialized reports matched the corresponding baseline exactly. Twelve combinations stopped at controls. Only the four clean controls reached the fake export callback, plus one clean setup call outside the comparison set. No diagnostic triggered an export. The only launcher evidence is structural. The helper has no native reader, launch selector, export callback or process invocation. A PowerShell syntax-tree check found zero command invocations. No launcher ran.
- The unchanged Python validator accepted two original synthetic frames and rejected all 104 variants with a new field or a diagnostic code in any existing check position. See [bounded results](observations.json).

## Reproduce offline

In Windows PowerShell 5.1 with existing Pester 3.4.0, run from the repository root.

~~~powershell
$r = Invoke-Pester -Script ./nexus/tests/W1Impersonation.Tests.ps1 -CodeCoverage ./nexus/tests/W1Impersonation.ps1 -Quiet -PassThru
if ($r.PassedCount -ne 10 -or $r.CodeCoverage.NumberOfCommandsAnalyzed -ne 28 -or $r.CodeCoverage.NumberOfCommandsMissed) { throw 'coverage' }
~~~

Run this optional validator check with the existing isolated Python interpreter from the same root.

~~~python
from pathlib import Path
import runpy
test = runpy.run_path("nexus/tests/test_w1_control_report.py")
validate, encode = test["validate"], test["encode"]
checked = 0
for fixture in ("CONTROLS", "SUCCESS"):
    frame = test[fixture]
    assert validate(encode(frame)) == frame
    for code in range(10, 14):
        candidates = [dict(frame, impersonation=code)]
        for pos in range(12):
            vector = list(frame["checks"])
            vector[pos] = code
            candidates.append(dict(frame, checks=vector))
        for altered in candidates:
            try:
                validate(encode(altered))
            except ValueError:
                checked += 1
            else:
                raise AssertionError
assert checked == 104
print("unchanged=2 rejected=104")
~~~

After correction all 128 prior tests passed. Pester ran 9 home, 5 W1 control and 14 WFP cases. Python ran 6 WFP, 24 W1 logon and validator, 16 Windows isolation, 13 discovery helper, 6 cache exclusion and 16 governance tests. Node ran 19 MCP and evidence-journey tests. Management calls used test doubles. Ruff lint and format, mypy, Nexus lint and formatting, repository verification (178 requirements and 67 tasks), Git whitespace and both strict OpenSpec checks passed. All 28 OpenSpec items validated. Git reported the pre-existing line-ending warning for the synced main spec.

No host or guest inventory, Sandbox, WSL, live tests, network probes, WFP operations, new grants, profile work, model use, installs, code outside tests or approved planning changes. The diagnostic does not qualify an alternative launch path.

## Checkpoint

The [manifest](inputs.sha256) extends the previous 135 inputs with its manifest and handoff, the two new test files and four evidence files including the [decision trail](decisions.tsv). Each LF-terminated row has the raw SHA-256 in lowercase, two spaces and the repository-relative forward-slash name. Sort by name and hash all manifest bytes including the final LF. A proposed next prompt stays outside the manifest.

Any actual measurement requires separate approval and fresh guest evidence. Preserve the baseline and isolate any proposed diagnostic transport from the existing authorization report. A positive result would still leave the two existing refusals and all role custody and job requirements unresolved.
