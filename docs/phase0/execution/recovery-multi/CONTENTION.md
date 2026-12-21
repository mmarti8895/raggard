# Competing recovery attempts on separate PostgreSQL connections

RG-P0-DEPS 4.2, after 1.1 and 7.3. CORE-009, CORE-011, CORE-012 and HUB-024. Based on d8dbca8 under [ADR 0015](../../../adr/0015-phase-zero-qualification.md). This checks competing attempts for one dispatch in the existing PostgreSQL 16.16 fixture. The [two-read experiment](REPORT.md) remains offline.

## Plan and reviews

Reuse the [pinned crash test](../recovery/REPRODUCE.md), preserve the original controls and final assertions, and contend for Alpha's durable read after WAL recovery. Keep Bravo's ambiguous outcome reserved. No schema, role, credential policy or installed input changes.

The first design review required the server to identify the blocking connection. Two overlapping client calls alone could have executed sequentially. The second required separate checks after revocation, rollback and commit. Counting a successful function return inside a transaction would have overstated final publication.

## Observations

The [live procedure](REPRODUCE.md) ran twice in separate disposable clusters. At 01:54:21 UTC on 21 December 2026 PostgreSQL reported backend 92 blocking 98. At 01:55:29 UTC the [retained run](observations.json) reported backend 91 blocking 97. Both observed the same three outcomes and executed the same child digest. Each wait used `pg_blocking_pids` with a 1.5-second detection bound, the existing two-second lock timeout and a five-second result timeout. No sleep determined the order.

| First transaction | Waiting connection after release | Committed publications | Alpha fence | Spent / reserved / available |
|---|---|---:|---:|---|
| Revoke the current grant and commit | Recovery returned 0. No saved payload was readable. | 0 | 1 | 21 / 12 / 67 |
| Settle, then roll back | Recovery returned 1 and saw one publication inside its own transaction. That transaction also rolled back. | 0 | 1 | 21 / 12 / 67 |
| Settle and commit | Recovery returned 0. A subsequent retry also returned 0. | 1 | 2 | 24 / 7 / 69 |

The controller restored the synthetic grant only after observing the revoked read denial. Alpha retained the original payload digest and guide v3 bytes [8,24). Bravo remained at 42 / 12 / 46 with no publication. Both roles retained the seven units lacking dispatch IDs. Each run passed the three preflights and original lab postflight. The two clean stops and one immediate stop per run passed the inherited process, socket, PID and guard checks.

The original evidence lacked connection identities and a fresh timestamp. The new oracle rejected that control. An initial script extraction split a nested Markdown fence and stopped before lab execution. The corrected parser uses the outer closing line. A first comparison of the executed child also failed because the test omitted the additional recovery SQL integrity assertion. The final [replay test](../../../../evaluation/dependencies/recovery/test_contention.py) independently reconstructs that assertion and the complete child. It checks all original observation fields except the changed process IDs, timestamp and child digest against the historical run.

## Reproduce and verify

Use the qualified profile and prerequisites in [REPRODUCE.md](REPRODUCE.md). The following PowerShell 7.7.1 invocation ran from the root. To inspect fresh evidence without replacing the retained result, read the final object in memory.

~~~powershell
$ErrorActionPreference="Stop"
$path="docs/phase0/execution/recovery-multi"
$contents=[IO.File]::ReadAllText((Resolve-Path "$path/REPRODUCE.md")).Replace("`r`n","`n")
$lines=& ([scriptblock]::Create($contents.Split('~~~powershell')[1].Split('~~~')[0]))
$lines | Select-Object -SkipLast 1
$record=$lines[-1] | ConvertFrom-Json -DateKind String
if($record.cleanup.Count -ne 3){throw "Missing shutdown evidence"}
$record | ConvertTo-Json -Depth 20
~~~

Run the [offline verification commands](REPORT.md#reproduction) with `$files+="$dir/test_contention.py"` immediately after the file list. Fifteen recovery tests and eleven prior handoff, cutover and switch tests passed. The three changed Python files covered 190 statements and 42 branches at 100%. This covers Python replay and accounting. SQL and the embedded lab scenario were exercised live. Ruff lint and formatting, mypy and strict OpenSpec validation passed.

| Input | SHA-256 over UTF-8 with LF |
|---|---|
| REPRODUCE.md | b19e74b7d3a22662e3f7f210722b2696c791ea2bae3f8155cb5fcefc2f5de67c |
| observations.json | 0c3da6b3b032578288aecfe8f82e569c14b7a0b3235181a4a773d79d8cc3da6f |
| test_contention.py | e7b386a46790fdba4f9a43610ac0ecd16a04a767e2ff488408495b53b40b01ea |

## Remaining work

Contenders waited on a shared row. No throughput or fairness measurement follows. The existing dispatch table still admits a single dispatch per owner. Multiple outstanding dispatches under one owner require a reviewed durable mapping with separate receipt identities, atomic shared accounting and further restart and contention checks. Keep 4.2 and runtime qualification open.
