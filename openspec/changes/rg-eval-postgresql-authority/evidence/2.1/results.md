# Task 2.1 offline development checkpoint

**Partial. Task 2.1 remains unchecked.** The operator confirmed owner review for Q development with synthetic values. This supersedes only the Q-dev row of the [prior provisional manifest](../provisional-lab.md) for this task. No Q execution, other development, staging, security exception, database change, live access or source work was approved. The CLI has four of eight tasks complete. No change to approved artifacts, ordinary launcher or production dependencies.

## Recovery and scope

HEAD f28be323a61b50005e941f2bcc07c5a419c79f6a with existing local changes. The lead owns both new Python files and evidence/2.1 only. Architecture, security and regression reviewers were read-only. Rechecked 299 raw inputs at d636f20686679057bfbb62215efc977fc1f65cd77378c140abb4a75f8e307a53, ten planning preimages at efe63f0a96be17047788f965912ec37f7f6018261c3b30ab2ffecb1f50ee1a78 and the [original gate dependencies](../../review.md#verify-the-planning-digest). Rechecked the report, all 281 source entries and the prior ten source planning preimages. Recovered all 219 earlier inputs using the [recorded reversal](../../../rg-eval-postgresql-source/evidence/results.md#recovery) against ten disposable copies. Removed the copies. The only planning normalization was prior task marks in memory.

## What passed

- PA01. The supervisor must provide independently pinned decisions and a one-use launch for the preflight purpose only. The existing authority validates profile and launch bindings. Run-specific inventory and limits digests bind the runner, input owner, root reference, executable and dependency records and finite bounds. An identical candidate digest alone has no authority. A reservation must consume the nonce and claim the clear root atomically under the deadline.
- PA04 preconditions only. The supervised inspection must report protected ancestors, read-only ownership, stability, isolation, clean system Python startup, loader and library identity, dependency verification and no connections or cluster starts. The harness checks the supplied observations and fixed manifest structure. It does not inspect live OS rights or map native code. Private socket authentication and database identity still require later qualification. The tests use synthetic member digests. [Reviewed inventory](inventory.md) distinguishes these from historical package records.
- PA07. Enforce one nondecreasing clock across the authority and inspection, separate age checks, original absolute cutoff, cleanup reserve and the smaller cleanup duration. Check usage against every supplied resource meter. The synthetic profile uses a 500 ms bootstrap budget, 100 ms cleanup, 50 ms freshness and a 40 ms interruption bound. Those are test values. Actual CPU, memory, I/O and blocking-call enforcement require an independently bounded supervisor. No live measurements.
- A trusted single supervisor holds the local fence through disposal and independent proof. Interrupted inspection removed its test-owned marker, preserved an unrelated sentinel and left no temporary root. Missing, late, mismatched or ambiguous proof leaves access unconfirmed. A fresh nonce cannot reopen that same supervisor. Cross-process serialization and durable recovery after owner loss require an actual trusted implementation. A failed quarantine callback requires operator reconciliation.
- Direct isolated script invocation without a channel refuses before application imports. Even a successful private check returns only a bounded status. No admission, credentials, SQL, listener or startup mechanism for the database exists in this harness.

## Red, green and review

The missing module import was a setup error. The incomplete guard then returned CHECKED instead of DENIED for a foreign tenant and the initial four tests had three failures. The expanded mutation suite exposed 53 failures and one interruption error. Covered expiry, tampered pins, interpreter and loader substitution, effective ownership, altered membership, every usage meter, cleanup failure, interruption, and repeated checks. A missing-proof double initially omitted its attempt record. Fixed the double without relaxing the assertion. Corrected invalid input typing in test cases without exclusions.

Architecture review selected a trusted observation port because walking candidate paths alone cannot prove ownership or effective exclusion. Security and regression reviews found that near-stale snapshots, rollback between clock readers, self-observation, cleanup exceeding its own limit and fresh-nonce reuse needed stronger checks. Eight failures reproduced in the first correction pass. A second pass isolated clock tests from unrelated freshness failures, required the existing Debian link and replaced entries at constant cardinality. Late reservation and lost or late release acknowledgments reproduced three more failures. Added pre-reservation cutoff checks, atomic deadline propagation and root quarantine. The combined lost acknowledgment and failed quarantine case incorrectly allowed another inspection. The retained local fence corrected it. Independent final security inspection confirmed the same-supervisor fix. External durable fencing remains open.

## Reproduce offline verification

Run [O and V](../../verification.md) at the repository root with task 2.1 and the four Python targets, offline npm, telemetry disabled, temporary coverage and cache locations and bytecode disabled. Also inspect coverage JSON for each named executable function, check that imported paths resolve to the expected files and require both coverage targets. The existing unit-test helper shares the earlier synthetic identity vectors. Run only the isolated refusal control below without a runner or staged runtime.

~~~powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
foreach ($mode in 'preflight','fixture','observations') {
    $diagnostic = & $py -I -S -B nexus/tests/postgres_authority_lab.py $mode 2>&1
    if ($LASTEXITCODE -ne 4 -or $diagnostic) { throw 'Unexpected ordinary invocation' }
}
~~~

| Check | Observed outcome |
|---|---|
| Authority discovery and coverage replay | 74 passed in 1.761 s and 74 passed in 4.550 s. Includes 31 new preflight tests. |
| Existing private authority | 371/371 statements, 54/54 branches and 31/31 named executable functions |
| New lab harness | 225/225 statements, 16/16 branches and 12/12 named executable functions |
| Ruff lint, format check and mypy | All four files passed. Python batch 9.704 s including static checks. Temporary cache directory removed. |
| Missing-channel processes | Three intentional exit codes of 4 and zero diagnostic output. No supervised success claimed. |
| CLI and engine, policy and workspace regressions | 1 and 66 passed with no skips |
| Historical dependency controls and cache exclusion | 6 and 6 passed |
| Strict OpenSpec change and tree, Git diff check and status | Valid and 32/32 passed. No whitespace errors. Existing line-ending warnings retained. |

Successful O and V commands exited zero. No network requests, cluster starts, runtime restoration, credential creation, host changes or Q runs. The absence of cluster operations is supported by the reviewed call surface, synthetic counters and refusal controls. No live observer was run.

## Next decision

The first unverified criterion is actual protected runner and input provenance under a fresh authenticated Q preflight. No production provider or runnable authenticated lab binding was found. An ordinary command cannot supply it. Require an independently reviewed supervisor, issuer and operator binding, effective input ownership and trusted snapshot measurements, exact run, channel, expiry, finite numerical limits, watchdog, isolated root, durable quarantine, independent empty-root inspection and bounded disposal. Reconcile the [artifact inventory](inventory.md) and unresolved security dispositions. Obtain separate permission for any missing supervisor implementation or changed staging mechanism. Require explicit per-run approval for sealed inputs and any offline restoration before use. No cluster start in 2.1. Require a genuine supervised receipt and externally confirmed cleanup before checking the task.

The new inputs.sha256 uses the [prior raw hashing convention](../offline.md#recovery). Include the previous 299 paths and their manifest, the two new Python files, extra repository provenance records listed in the new manifest, and this directory except inputs.sha256 itself. Verify the original closed set with the new evidence/2.1 directory excluded only from that earlier set. Hash the new files separately. The checkpoint is a seal for offline review. It cannot authorize future supervisor bytes or substitute for a staged runtime manifest.
