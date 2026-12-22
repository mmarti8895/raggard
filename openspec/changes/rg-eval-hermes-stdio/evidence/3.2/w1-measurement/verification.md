# W1 live diagnostic | Partial checkpoint

**Decision.** The one Windows Sandbox measurement finished within budget and failed both W1 prerequisites again. Primary-token assignment was absent. Two unexpected ordinary directories were observed. Both independently block W1. No role launch, WFP export, policy change, grant, model operation, profile or WSL run occurred. Stop here for this environment.

## Recovery and scope

Rechecked [143 input files](../w1-impersonation/inputs.sha256), the preceding 135, 129, 120, 109, 98, 88, 69 and 51 input sets, the Stage 1B packet, the planning aggregate with task ticks normalized, and the reviewed patch reversal. Verified the historical 42-file archive against the earlier inputs. Preserved the spec sync, approved plans and prior evidence. OpenSpec 2.4.1 returned spec-driven and 7 of 9 complete. The first unmet condition remains the Windows isolation prerequisite of [Task 3.2](../../../tasks.md), FR-08/09 and SCN-07. The new observation has no authorization effect.

## Measurement

The [procedure](commands.md) used one fresh guest and a single interactive scheduling marker. Only the independently checked ExistingLogin token and challenge permitted the two readers to run. A successful native privilege command and complete parse are required. A silently truncated but otherwise valid native response cannot be independently detected. No directory traversal or recording of names. The top-level count includes every non-excluded entry, with no new exclusions. Only the bounded ASCII record was read after disposal. The historical authorization schema is unchanged.

| [Recorded fields](observations.json) | Observed | Interpretation |
| --- | --- | --- |
| Identity and challenge | 1 | Passed for this measurement |
| Primary assignment and quota | 4 | Assignment absent, quota present |
| Impersonation | 10 | Present, without evidence of enablement or usability |
| Home metadata | 2 | Nonempty and blocking |
| Ordinary, flagged, reparse, unknown, overflow | 2, 0, 0, 0, 0 | Two unexpected directory entries. No claim about origin or safety. |

The diagnostic returned 3 for a blocked baseline. The external observer completed successfully. Its exit does not override that refusal. The exact record contained 20 bytes. Compare the [prior control refusals](../w1-controls/observations.json). A fresh count does not establish the entries' identity across guests.

| Phase | Seconds | Limit |
| --- | ---: | ---: |
| Owned guest / desktop / marker | 2.218 / 4.062 / 11.984 | Within startup |
| Request including report availability | 3.906 | 10 |
| Total startup including request | 15.890 | 20 |
| Guest absent / total cleanup | 1.672 / 1.688 | 5 |

One attempt, no retry. Post-disposal marker confirmation and report validation passed. Dedicated staging was removed. Independent external counts for owned guest, all guests and remaining staging directories were zero. This proves diagnostic disposal only.

## Behavioral checks and independent review

- All five initial PowerShell tests failed on the legacy generic control result. Four of five Python tests failed on a plain JSON decoder that permitted invalid records or exposed unbounded parse errors. The separate collector and bounded validator passed all ten initial tests.
- Independent regression review demonstrated that inconsistent case in either prerequisite name could look like absence. An added Pester case failed, then passed after rejection as incomplete and malformed. The reviewer rechecked three ambiguous examples and two canonical controls and ran seven simulated watchdog tests.
- Security review required exclusive output creation. A disposable synthetic collision check confirmed overwrite refusal and unchanged bytes. Architecture review recommended counting unexpected regular files as unknown. Both changes were in the reviewed procedure before use. All three reviewers cleared only this measurement.
- Checked the exact compact PowerShell syntax and three supervisor layers before launch. Exercised synthetic identity failure and the two simultaneous refusals with compacted helpers. Revalidated the 143 entries and seven procedure and helper hashes before dispatch.
- The final run passed 149 tests. The six new Pester cases covered 32/32 helper commands. The five Python cases covered 57/57 statements and 24/24 branches across the validator and tests. Coverage applies to these test helpers. The operator procedure is a manual integration check.
- Prior regressions passed 38 Pester cases, 81 Python cases and 19 Node cases. These cover synthetic controls, lifecycle and discovery helpers, cache exclusion, governance, MCP and evidence journey. Ruff lint and formatting, mypy, Nexus lint and formatting, repository checks for 178 requirements and 67 tasks, Git whitespace and both strict OpenSpec validations passed. The tree contained 28 validated items.

## Remaining dependencies

The [launch review](../w1-learn/review.md) has one newly observed prerequisite for the alternate route. Nothing here proves pre-execution job ownership, restricted identities, exact handle custody, desktop isolation or cleanup on owner loss. Keep the baseline unchanged. The [Linux record](../stage-1b-run/verification.md) still reports ABI 3 without verified equivalent enforcement. Both platforms need isolation before separately approved model staging and genuine tool events. No Task 3.3 work.

The [manifest](inputs.sha256) carries forward the prior raw files, prior manifest and handoff, four test files and local evidence. Sort by repository-relative forward-slash name. Each line is lowercase SHA-256 of raw bytes, two spaces, name and LF. Hash the complete manifest including its final LF. Exclude its own bytes and the next prompt.
