# Two outstanding reads, one publication and a restored withdrawal

RG-P0-DEPS 4.2 after 1.1 and 7.3, CORE-009, CORE-011, CORE-012 and HUB-024. The durable recovery agent ran the revised fixture at `ae3eb8e` from base `8020d3a` under [ADR 0014](../../../adr/0014-phase-zero-tracks.md) and [ADR 0015](../../../adr/0015-phase-zero-qualification.md). Keep 4.2 open for the other selected replacement contracts.

## What changed

The [prior controller](CONTENTION.md) could reserve just one new read per owner. The [SQL extension](../../../../evaluation/dependencies/recovery/joins.sql) adds two required branches to each migrated job. Each branch has a reservation, original fence, optional measured usage and evidence, and a settlement fence. Owner, digest and revision bind each branch to its original transfer. A receipt can settle once. A later valid lease can settle recorded usage but cannot invent an outcome or repeat a dispatch.

The first design review required one budget per owner, a stable lock order and no bypass through the previous single-dispatch calls. Each operation locks the three checkpoint tables in cutover order before the clock, grant and job. It holds those locks until the account transaction ends. The second review required actual blocking observations, committed state after rollback and isolation of a restored backup until current grants were reconciled. The lead approved the synthetic mapping and requested explicit revision checks during receipt processing. The final script checks these predicates alongside the composite foreign keys. An active new grant with the same digest cannot approve the old review again or disclose the old payload.

The graph still waits at the original review barrier. Its target executes a fixed two-input join after approval. All writes go through the isolated test controller. Owners and the reviewer use separate SCRAM logins. The new tables use row security and have no owner-login grants. The two controller connections exercise overlapping database transactions. No external worker, model call, cache or recursive task ran.

## Observations

The [retained run](joins.json) began at 14:08:29 UTC on 21 December 2026. A separate fresh run at 14:08:50 matched every deterministic field. Both passed the driver, namespace and index preflights, six guarded stops and the host postflight. PostgreSQL 16.16 ran with fsync, synchronous commit, full-page writes and checksums. Each run had one immediate stop and five clean stops.

| Observation | Alpha spent / reserved / available | Bravo spent / reserved / available |
|---|---|---|
| Two outstanding reads, five and four units | 21 / 16 / 63 | 42 / 16 / 42 |
| WAL replay after an interrupted second settlement | 24 / 11 / 65 | 42 / 16 / 42 |
| Both settlement contenders rolled back | 24 / 11 / 65 | 42 / 16 / 42 |
| Committed retry, then cold restore | 25 / 7 / 68 | 42 / 16 / 42 |

- PostgreSQL identified the blocker with `pg_blocking_pids` in six races. A request for 68 units failed after the first five-unit reservation left 67. After rollback, a waiting settlement could succeed inside its transaction. Both transactions rolled back and left no publication. After commit, the waiting duplicate made no change. Replay waiting on a grant withdrawal returned blocked.
- Alpha's left charge of three survived at fence 1. The right receipt of one survived, but its settlement, publication and journal entry rolled back on immediate stop. An expired fence and a superseded worker failed. Fence 2 settled the recorded right receipt, publishing once with guide v3 bytes [8,24). A refused publication rolled back the entire settlement. Expiry, cancellation, superseded or withdrawn grants, changed checkpoint writes and forged evidence all prevented the join.
- Bravo lost an uncommitted receipt on restart. Both reservations remained, as did seven inherited units per owner without dispatch IDs. The old worker could record Bravo's read in a rolled-back control before lease expiry. Its replacement could neither record an outcome for that old attempt nor settle it. Cancellation prevented a later claim. No usage estimate released an unknown reservation.
- After clean shutdown, the controller copied 41,469,866 bytes to a separate directory on the private memory filesystem. It compared each file's size and SHA-256 against the stopped source on both copy and restore. It withdrew Alpha at revision 2 **after** backup. The restored cluster initially rejected all three SCRAM logins. The controller reapplied the newer grant state and verified it before reopening. Alpha saw zero payloads and Bravo saw only its own. Subsequent revision 2 for Bravo retained the same digest but denied its old review retry and payload. Both source payloads, thread seals, version pairs, settlement fences and journal records survived.

Independent review identified a race between the source seal check and settlement. With the previous SQL, an overlapping writer held a changed checkpoint while settlement returned 1. The live regression failed with `('writer_first', 'completed before release', 1)`. The fixed procedure takes shared table locks on `checkpoints`, `checkpoint_blobs` and `checkpoint_writes` before it computes the seal.

- With the writer first, backend 97 waited on 94. After the change committed, the waiting settlement returned zero and the account stayed at 24 / 11 / 65. The controller restored the synthetic task path and checked the original seal.
- With settlement first, the controller observed all three granted locks. Backend 99 waited on 94. After settlement rolled back, the writer could change the source. It then rolled back too. The original seal, balance and zero publications were verified again. All six contention cases completed within the existing bounds without a deadlock. The shared table locks also delay unrelated source writers. This price applies to the fixture and needs evaluation before any production design.

The first [replay check](../../../../evaluation/dependencies/recovery/test_joins.py) against historical observations failed on the single-dispatch balances. The first live result exposed a reconstruction error in the test. Its expected child digest omitted the parent SQL integrity assertion. Including that assertion reproduced the executed code. Fault-injection and revision-change tests also initially lacked observation fields. Subsequent live runs collected the required outcomes. The final SQL tests exercise both paths of each procedural decision, including invalid operations, a non-advancing grant revision and a transaction-local refusal of publication.

## Reproduce

Use PowerShell 7.7.1 on Windows, the [approved WSL lab](../../../../evaluation/dependencies/postgres_controls/WSL.md), and the exact [parent inputs](../recovery/REPRODUCE.md). Run from the repository root. This invokes the [live script](JOIN-LAB.md) in a new private namespace and compares its results in memory. The controller generates disposable credentials and retains no secret or database copy.

```powershell
$ErrorActionPreference="Stop"
$path="docs/phase0/execution/recovery-multi"
$contents=[IO.File]::ReadAllText((Resolve-Path "$path/JOIN-LAB.md")).Replace("`r`n","`n")
$lines=& ([scriptblock]::Create($contents.Split('~~~powershell')[1].Split('~~~')[0]))
$lines | Select-Object -SkipLast 1
$record=$lines[-1] | ConvertFrom-Json -DateKind String
if($record.cleanup.Count -ne 6){throw "Missing shutdown evidence"}
$record|Select-Object started,child_sha256,backup_bytes,cleanup,stop_modes |Format-List
$retained=Get-Content "$path/joins.json" -Raw | ConvertFrom-Json -DateKind String
foreach($key in $retained.psobject.Properties.Name){
 if($key -notin "pids","started","races","backup_bytes","restored_bytes"){
   if(($retained.$key |ConvertTo-Json -Depth 20 -Compress) -ne ($record.$key |ConvertTo-Json -Depth 20 -Compress)){throw "Mismatch $key"}
 }
}
if($record.races.Count -ne 6){throw 'Expected six competing transactions'}
foreach($i in 0..5){
 $race=$record.races[$i]
 if(($race[0..3]|ConvertTo-Json -Compress) -ne ($retained.races[$i][0..3]|ConvertTo-Json -Compress) -or $race[4] -eq $race[5] -or $race[6].Count -ne 1 -or $race[6][0] -ne $race[4]){throw 'Unexpected race'}
}
if($record.started -eq $retained.started -or $record.backup_bytes -ne $record.restored_bytes){throw 'Unexpected second run'}
"All deterministic observations match"
```

For offline checks, use the frozen repository development environment, Python 3.12.10, coverage.py 7.18.0, Ruff 0.17.7, mypy 1.18.2 and the local OpenSpec CLI on PATH.

```powershell
$py=".venv/Scripts/python.exe"
$env:OPENSPEC_TELEMETRY="0"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:MYPYPATH="."
$env:COVERAGE_FILE="$env:TEMP/rg-join.coverage"
$d="evaluation/dependencies/recovery"
$test="$d/test_joins.py"
& $py -B -m coverage run --branch -m unittest discover -s $d
if($LASTEXITCODE){throw "Tests"}
& $py -m coverage report --fail-under=100 -m $test
if($LASTEXITCODE){throw "Coverage"}
& $py -m ruff check $test
if($LASTEXITCODE){throw "Ruff"}
& $py -m ruff format --check $test
if($LASTEXITCODE){throw "Format"}
& $py -m mypy $test
if($LASTEXITCODE){throw "Types"}
& $py -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
if($LASTEXITCODE){throw "Adjacent"}
openspec.cmd validate rg-p0-deps --strict
if($LASTEXITCODE){throw "OpenSpec"}
git diff --check
```

All 25 recovery tests and 11 adjacent tests passed. The Python replay file covered all 63 statements and four branches. Ruff lint and formatting, mypy, strict change validation and whitespace checks passed. These coverage.py figures cover the Python test file. The PostgreSQL functions and embedded scenario ran in the real lab without a SQL coverage extension.

| Artifact | SHA-256 over UTF-8 with LF |
|---|---|
| joins.sql | e506722cd2308f54327fb6b4d457ff8ad3fba78e97b00eed5084bf9fd69dc161 |
| JOIN-LAB.md | 37496bcabce369822001347c3713e439b99ca64668b35ea5381d1cc7472855a7 |
| test_joins.py | 19c8a3793c0dae0e806b9a21d106d1b64ff8db00e9e09bb85443ff0f46c71618 |
| joins.json | 6866945c6036165ab07d91a0ac0eacdc5b4c7b3836ae9e862ece5b56424cf027 |
| Executed child | d3a0430e9c6d8a8faf8f6191e8d12f93f46df879f94558a43b2d584f61320b98 |

## Migration costs and limits

Each job adds two rows, serializes competing updates to the same root, and rechecks the full source thread. The stopped-cluster procedure needs downtime, private space for both copies plus the backup, and an authoritative post-backup policy snapshot. To roll back the experiment, omit the extension and use the original fixture in a new disposable cluster. Never downgrade a live two-read account into the single-read table.

This verifies a bounded LangGraph 1.2.25 to lightweight/1 handoff. It leaves arbitrary DAGs, production worker authorization, multiple active revisions per owner, provider billing, reconciliation against an external policy service, timed recovery targets and independent runtime comparison unverified. Next, inventory remaining selected dependency adapters against their outstanding replacement contracts. Keep the production and matched-runtime gates separate.
