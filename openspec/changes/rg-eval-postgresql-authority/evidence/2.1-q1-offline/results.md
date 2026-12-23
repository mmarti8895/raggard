# Task 2.1 offline supervisor verification

Partial at f28be323a61b50005e941f2bcc07c5a419c79f6a with existing uncommitted work. The first unmet requirement is authenticated operational custody under PA01. [Decision and input identities](decision.md) record what is missing. Task 2.1 and its dependents remain open, 4/8 complete. No A or L permission.

## Recovery and approved changes

1. Verified the original ten-file plan efe63f0a96be17047788f965912ec37f7f6018261c3b30ab2ffecb1f50ee1a78, all 347 inputs and [earlier recovery](../2.1-supervisor/results.md#recover-this-revision). Repeated 327, 299, 281 and 219 checks, the source ten-file seal and prerequisite report. Both prior disposable reversal procedures passed.
2. Verified [the raw patch](../2.1-amendment/proposed.patch) at 67fe4de639f396f30350a1428d8a32e98b7ff5950479b475585b2c49dfd4c0c6. Applied and reversed with git -c core.autocrlf=false in a disposable OpenSpec copy after --check in each direction. Strict change and 32/32 tree passed there. Confirmed the original bytes. In the repository used apply --check then apply once with --directory=openspec/changes/rg-eval-postgresql-authority. Only design, review, delta spec, tasks and verification changed. Preserved all checkboxes and review.sha256. Verified all ten [proposed hashes](../2.1-amendment/proposed.sha256) and planning aggregate 865bf5fc6509a3d06b3515507cb8fdbea50054bafd11ee457fbb30d496df1a69.
3. Implemented only [the private supervisor](../../../../../nexus/tests/postgres_authority_supervisor.py) and [its synthetic suite](../../../../../nexus/tests/test_postgres_authority_supervisor.py). No edits to authority, lab harness, production, interfaces, dependencies or previous evidence. No public API or user-facing change.

## Behavioral evidence

| Requirement and suite | Red | Green |
|---|---|---|
| PA07 MeterTests | After the missing entry point, a permissive meter gave 73 failed assertions and one malformed-vector indexing error in four tests. | Five finite role partitions, aggregate ceilings, precharge, exact types, descriptor cap and monotone high-water checks. |
| PA01 CustodyTests, PA04 and PA07 InspectionTests | Direct lab delegation and an unconditional worker response produced 54 failed assertions across the initial 24 tests. The first integration left scratch active when the transition to INSPECTING failed. | Validate operator, issuer, independent pin, private handoff and one-use commitment. Exclude competitors before staging. Dispose on failed inner reserve. Preserve blocked state across adapter restart and acknowledged or uncertain transitions. |
| PA01, PA04, PA07 ReviewCases | Reviewer reproductions failed 13 assertions across ten checks, including excess CPU, malformed predecessor, loss of custody, interruption, killed worker and stale decisions. | Reject unsupported controls and lost proof, validate both usage sources and the independent exit witness. No successful result from a failed worker. Check direct refusal and cache exclusion. |
| PA04 ProjectionTests | Ten failures when synthetic source bytes and complete headers were ignored. Oversized metadata still caused a read on the first fix. | Precharge the full logical read ceiling, check headers and exact links, hash bounded blocks and reject short, changed, trailing or missing members before synthetic materialization. A normal fixture has 1,963 hashed members and three links. |
| PA01 and PA07 wait regressions | Four failures across three added tests. Revocation after inventory allowed 3,926 reads, delayed proof reached the worker and a late final slot read returned success. | Current policy checked at each read boundary. Zero reads after inventory revocation and only one when revoked inside the first read. Reject stale facts before worker dispatch and recheck freshness after the final custody wait. |

The synthetic success path verifies RESERVED, INSPECTING and PENDING_ACK in order. The last state requires independent issuer reconciliation. Fault controls verify no foreign cleanup, no reuse, interruption cleanup, quarantine on uncertainty and rejection after lost final acknowledgment. No Q receipt or OS enforcement result exists.

## Commands and outcomes

Run [O and V](../../verification.md) from the repository root with task 2.1 selected, all three targets and all three test files. Use isolated temporary COVERAGE_FILE, MYPY_CACHE_DIR and RUFF_CACHE_DIR. Disable OpenSpec telemetry and npm update checks and use the cached CLI. Inspect coverage JSON with the same interpreter and verify the exact module paths and all named functions containing executable statements.

| Check | Final result |
|---|---|
| Python unittest discovery | 124 passed in 9.681 s including 42 supervisor tests |
| Coverage replay | 124 passed in 35.282 s. All three modules reached 100% lines, branches and named functions. |
| Authority | 371/371 statements, 54/54 branches, 31/31 functions |
| Lab | 234/234 statements, 20/20 branches, 13/13 functions |
| Supervisor | 294/294 statements, 32/32 branches, 23/23 functions |
| Ruff check, format --check, mypy | Passed for six files |
| Direct isolated processes | Lab preflight, fixture and observations and supervisor preflight each exited 4 with empty stdout and stderr. No mode ran. |
| Node exclusive PostgreSQL launcher and engine, policy, workspace | 1 and 66 passed, zero skipped |
| Historical PostgreSQL controls and cache exclusion | 6 and 6 passed |
| V | Strict change, strict tree 32/32 and git diff --check passed. Git status retained unrelated work. New files inspected separately. |

All final suite commands returned zero. Direct refusal child codes were expected and asserted separately. Replays and reviewer subsets are excluded from the 203-test total. First lint, typing and coverage passes exposed import order, malformed test typing, loop binding, exception handling and missing refusal coverage. Fixed and reran. The command environment blocked an initial combined PowerShell check with recursive cleanup before it ran. The replacement used Python TemporaryDirectory for test-owned analysis caches. Verified temporary roots removed.

~~~powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -B -m unittest nexus.tests.test_postgres_authority_supervisor
& $py -B -m unittest nexus.tests.test_postgres_authority_supervisor.ReviewCases nexus.tests.test_postgres_authority_supervisor.ProjectionTests
& $py -I -S -B nexus/tests/postgres_authority_supervisor.py preflight
if ($LASTEXITCODE -ne 4) { throw 'Expected refusal' }
~~~

## Independent review

Security and architecture identified predecessor binding, stale authority across waits, lost claim acknowledgment, interrupt handling, signer cutoff and incomplete worker-exit evidence. Regression review independently reproduced false acceptance and strengthened the negative controls for exact response size, changed control membership, slot state and pre-dispatch refusal. A fresh engineering review found the three wait gaps above. A final independent reviewer reran all 18 review and projection cases successfully. Operational owner evidence is still missing. No connections, restored assets, credentials, privileged calls or cluster launches. No live Q, model, browser, production integration or later task verification.

## Reproduce this checkpoint

Verify this sibling's inputs.sha256 against the externally reported digest. Each row is lowercase SHA-256, two spaces, slash-separated repository-relative path and LF. Reject duplicates, traversal, links, extra rows and missing paths. Sort by UTF-8 path bytes. Rehash current raw bytes for the previous 347 paths, their manifest, six amendment files, two new Python files and this sibling's three Markdown files. The manifest excludes itself. No task mark normalization for raw entries.

For historical verification copy the ten amended planning files and original seal into a new temporary root. Run git -c core.autocrlf=false apply --reverse --check with the absolute approved patch, then repeat without --check in that temporary root only. Verify the original seal with just the four completed task marks normalized in memory. Use the five reversed raw preimages for the 347-entry manifest and all earlier checks. Exclude this sibling and the amendment from historical closed-set enumeration. Follow the [prior instructions](../2.1-supervisor/results.md#recover-this-revision) for both earlier reversals. Remove the disposable copies. This recovery passed after integration.
