# Task 2.1 native Linux supervisor, offline evidence

The [approved task](../../tasks.md) remains open. This is an offline partial candidate on Windows at Git revision `a04a88bbdff83fa6d4266dcffc75661d30dc4d11` plus the uncommitted files in this checkpoint. [Q1](../../design.md#q1-qualify-the-preflight-supervisor-only) still lacks a protected authenticated OS provider and separately authorized preflight. No real grant, proof value, credential, staging, database, network or host operation was used.

## Recovery before editing

The original ten-file Q1 plan matched `865bf5fc6509a3d06b3515507cb8fdbea50054bafd11ee457fbb30d496df1a69`. The source aggregate matched `098920a0ea564d1b31ff4c6ef32bb13930ae67613f76403ff80d71aa88074719`. The [Linux review](../linux-review/README.md), architecture review and prerequisite report matched their recorded hashes. The 359 raw authority rows comprised 294 current bytes, 54 exact archive copies and 11 Git reconstructions. The source rows comprised 216 current, 54 archived and 11 reconstructed. All 347, 327, 299, 281 and 219 earlier rows matched after the [historical reversals](../2.1-q1-offline/results.md#reproduce-this-checkpoint) in a non-repository temporary copy.

Checked and applied [authority.patch](../linux-review/authority.patch) in the copy. Reversed and verified the original bytes there. Ran git -c core.autocrlf=false apply with --directory=openspec/changes/rg-eval-postgresql-authority and an absolute patch path in the checkout, first --check then exactly once. All ten proposed hashes, the normalized aggregate `c0a620a48fcc9746e6d62073c8621fb9099c2f145bb01f812812fe142e832632` and raw aggregate `142f9c6ddf713a1e8fa564f8b76ec2ea2652b6228f4aca41605ac92bbbc0ce54` matched. Preserved the four completed marks, original review.sha256, both source seals and prior evidence. No source patch application.

## Red, green and independent review

| Requirement and test | Observed failure | Correction and passing evidence |
|---|---|---|
| PA01, PA07 CustodyTests | 3 failures in 13 tests. Matching old five-process caps, Windows identity and missing final usage all returned CHECKED. | Require a native host, login session, console and operator binding. Check current controls and independent custody before release. Reject earlier topology and unproved exits. |
| PA01, PA07 MeterTests and CustodyTests | Existing meter rejected all five new four-role setups. The valid full run returned DENIED. | Bind distinct caps and process readings in initiator, guardian, controller and worker order. Require two bound processes before consumption and all four after reservation. Retain all five independent byte categories. First green included 48 supervisor tests. |
| PA04 ProjectionTests | No new projection implementation. Repeated the retained substitution, loader, partial-read, member and worker negative tests. | The measured projection and independent worker comparison remain mandatory. No runtime archive loaded. |
| PA01, PA04, PA07 NativeReview | 10 failures across five initial review tests. The supervisor accepted lost confirmation during the last slot wait, a blank console, missing controller observation and six independent usage underreports. Legitimate early worker retirement failed. | Verify custody in the post-wait attestation, require printable trimmed bindings, reconcile every snapshot measurement before comparison, freeze terminal charges and prove controller exit under a fresh challenge before PENDING_ACK. Added substitution, restart and retired-worker controls. All eight NativeReview cases passed independently. |

Security reproduced the slot race, blank identifiers and understated usage. Architecture identified the missing post-controller observation. Engineering identified simultaneous finalization and missing normal controller proof. Independent regression review reran NativeReview after fixes and reported no remaining material offline defect. Initial mypy identified three malformed fixture type errors. Ruff subsequently identified loop capture and a call in a default argument. Corrected the fixtures without suppressions. All six targets passed both tools.

## Final checks

Run [O and V](../../verification.md) at the repository root with task 2.1 selected, all three implementation modules and their three test files. Use an isolated temporary directory for COVERAGE_FILE, MYPY_CACHE_DIR and RUFF_CACHE_DIR. Disable telemetry and update checks. Windows CPython 3.12.10, coverage 7.18.0, mypy 1.18.2, Ruff 0.17.7, Node 24.14.0, Git 2.53.0.windows.1 and offline OpenSpec 2.4.1.

| Check | Observed |
|---|---|
| Python unittest discovery | 138 passed in 15.143 s including 56 supervisor tests |
| Same suite under branch coverage | 138 passed in 51.163 s. All three modules imported from their exact paths. |
| Authority | 371/371 statements, 54/54 branches, 31/31 named functions |
| Lab | 234/234 statements, 20/20 branches, 13/13 named functions |
| Supervisor | 362/362 statements, 36/36 branches, 25/25 named functions |
| Node CLI profile refusal | 1 passed |
| Engine, policy and workspace | 66 passed |
| Database dependency profiles and cache exclusion | 6 and 6 passed, including separate supervisor source inspection within the unit suite |
| Direct entry | Lab preflight, fixture and observations plus supervisor preflight each exited 4 with zero stdout and stderr bytes |
| Strict validation | Both PostgreSQL changes passed. Whole tree 32/32 passed. Git diff --check exited 0 with existing line-ending warnings. |
| Scope | Only approved authority plan, supervisor and test edits plus new local evidence. No application or source changes. |

The suites total 217 passing cases excluding the coverage replay, review subsets and direct entry checks. Inspect coverage JSON per module. Count nonempty names with executable statements, require zero missing statements and branches per file and no missing executable function lines. The coverage tool excludes protocol declarations. No exclusion configuration changed.

### Reproduce the interruption and recovery checks

~~~powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -B -m unittest nexus.tests.test_postgres_authority_supervisor
& $py -B -m unittest nexus.tests.test_postgres_authority_supervisor.NativeReview
& $py -I -S -B nexus/tests/postgres_authority_supervisor.py preflight
if ($LASTEXITCODE -ne 4) { throw 'Expected refusal' }
~~~

The synthetic Host run reached CHECKED and PENDING_ACK with no active test scratch. Removing trusted-namespace denied before reservation. KeyboardInterrupt at the held worker returned CLEANUP_UNCONFIRMED and QUARANTINE. Losing the final acknowledgment returned CLEANUP_UNCONFIRMED and retained PENDING_ACK. Reconstructing each consumed record in a new Host denied replay. Only independent reconciliation can admit a new generation. No simulated receipt can authorize a real attempt.

## Reconstruct the candidate

Verify the externally supplied SHA-256 of inputs.sha256. Hash raw bytes at sorted unique repository-relative UTF-8 paths, lowercase SHA-256, two spaces and LF per line. The set is the previous 359 paths remapped to the 2026-12-23 catalog and folder archives where necessary, that manifest itself, the architecture review, every Linux review file and this sibling except its manifest. No normalization. Reject links, traversal, duplicates, omissions or extra rows.

In a disposable non-repository copy, use git -c core.autocrlf=false apply --reverse --check and then --reverse with absolute patch paths. Reverse [supervisor.patch](supervisor.patch) at the copy root and the approved authority.patch at the authority change root only. Check restored file hashes, then use the [archive and Git procedure](../2.1-architecture-review.md) for the historical 359 rows. Continue the prior recovery through 219. Never reverse in the checkout.

[Owner decisions and execution prerequisites](decision.md) remain separate.

## Verification housekeeping

The temporary recovery copies were disposed. Automatic approval review rejected both recursive and individually checked removal of the separate local coverage, Ruff and mypy cache directory with “blocked by policy”. Read-only inspection found 370 entries and zero links. The cache remains outside the repository and candidate. No operational resources were created. A PowerShell JSON display initially rejected the unnamed module scope. The Python coverage check and PowerShell hash-table read succeeded. The first disposable replay guard incorrectly checked the absolute temporary destination for relativity. Checking the manifest path before joining it to the temporary root allowed the complete replay with unchanged historical inputs.
