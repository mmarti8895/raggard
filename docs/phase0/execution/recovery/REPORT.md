# Paused workflow recovery

RG-P0-DEPS 4.2. CORE-009, CORE-011, CORE-012, HUB-024. Based on 2517eb2 and the [isolated graph fixture](../postgres-cutover-56/REPRODUCE.md) under [ADR 0014](../../../adr/0014-phase-zero-tracks.md). Synthetic data only.

Plan. Preserve the two reviewed pauses and move each pending review to the lightweight SQL controller. Verify same-ID changes, failed transfers and interrupted settlement. Check dispatch, permission, budget and process counts after recovery.

First review. Checkpoint IDs alone miss edits to pending writes or blobs. Seal the complete thread while writers are excluded and carry the verified pending review only. Other shapes cannot transfer.

Second review. A replacement worker must never infer that a missing result permits a second action. Preserve both imported reservations, require a matching read outcome, and compare denied, interrupted and completed cases separately. The fixture controller is trusted. No general graph conversion or provider execution.

## Observed results

[Run the live checks](REPRODUCE.md) using PowerShell 7 and the approved Ubuntu 24.04 WSL lab. The [target SQL](../../../../evaluation/dependencies/recovery/recover.sql) extends the pinned recovery and handoff tables. It adds a transfer receipt, a stricter saved-payload read policy and a single durable outcome for the synthetic read. Keep the prerequisites and preflight guards intact. Only a disposable cluster inside the reviewed private namespaces can participate.

On 20 December 2026 the [live run](observations.json) passed the three preflights, verified the original 38-wheel environment and three additional graph wheel hashes, and ran PostgreSQL 16.16 through three lifetimes. The middle immediate shutdown interrupted an open transaction. The final server observed WAL recovery. All servers stopped and their sockets, processes and PID files were checked. The original lab passed its postflight.

- The first implementation compared checkpoint IDs only. The assertion requiring a blocked transfer failed when a pending write changed under the same ID. The revised controller compares all checkpoints, writes and blobs for the thread and checks the current approved payload hash. Separate same-ID changes to all three tables now blocked transfer. Disconnecting before commit left zero saved documents and zero migration records.
- Both LangGraph 1.2.25 pauses carried one pending review. The controller verified the pending interrupt against the graph and pinned payload before each transfer to lightweight/1. The old representation became invisible to each owner. Repeating both authenticated approvals after restart returned receipts 1 and 2 again. A changed policy revision, revoked grant and expiry each blocked a transfer retry, saved payload read and recovery.
- A cancellation test initially returned replay. Independent Codex review flagged the same case. The controller now checks cancellation before replay. The updated live run rejected both transfer and settlement after cancellation. A mismatched dispatch receipt rolled back lease takeover.
- Alpha retained a durable read of guide revision v3, bytes 8 through 23. Its interrupted settlement rolled back. The old worker lost its lease. Recovery published once with fence 2 and charged three of five units. Spent, reserved and available changed from 21/12/67 to 24/7/69. The seven imported units lack dispatch IDs and stayed reserved.
- Bravo's in-flight outcome rolled back. The controller did not retry or settle this ambiguous action. Bravo remains running with an expired lease. Its 42/12/46 balance includes the earlier seven units and a five-unit reservation for this read.

## Verification

Run these commands from the checkout root. Python replay checks bind the retained observation to the composed child and SQL digests.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg-recovery58.coverage"
$file="evaluation/dependencies/recovery/test_ledger.py"
uvx --offline ruff check $file
uvx --offline ruff format --check $file
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg58-mypy" --check-untyped-defs $file
uvx --offline coverage run --branch -m unittest discover -s evaluation/dependencies/recovery
uvx --offline coverage report -m --fail-under=100 $file
python3.12.exe -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
openspec.cmd validate rg-p0-deps --strict
openspec.cmd validate rg-p0-runtime --strict
~~~

All listed commands exited 0. The four new replay tests covered 48 statements and four branches at 100%. Eleven previous handoff, cutover and switch tests passed. Ruff lint and formatting, mypy and strict validation passed. A broader Windows discovery attempt imported Linux-only tests requiring resource and failed at import. The commands target the three affected suites explicitly. The SQL and live scenario ran against the real database separately from Python replay coverage.

## Qualification boundary

This proves one versioned, one-way mapping under a cooperating controller with fixed synthetic grants. An unresolved write cannot be moved as executable work. The procedure admits only the pinned review interruption. The original records remain in the disposable source under row policies until teardown. The controller briefly locks the graph tables and reads the whole thread. This serializes transfers across owners and costs a scan of the thread per check. A different graph, multi-level ledger, parallel join, online migration or new source version requires its own mapping and evidence. No claim of remote exactly-once execution, reference performance or production acceptance. Keep 4.2 and runtime 1.2 open.
