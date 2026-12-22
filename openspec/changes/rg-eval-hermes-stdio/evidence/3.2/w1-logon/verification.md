# W1 logon readiness | Partial checkpoint

21 December 2026. Task 3.2, FR-08/09 and SCN-07. **Readiness passed. Read-only inventory failed.** One authorized Sandbox ran. No retry. [Tasks](../../../tasks.md) 3.2 and 3.3 stay unchecked.

## Recovery

At Git `6c31cae17cb10382e8db34757a5b66f2cb904322` on initial-scaffolding, repeated the [previous recovery](../stage-1b-run/verification.md) before edits and before launch. Verified the separately confirmed [manifest](../stage-1b-run/inputs.sha256) SHA-256 `05433dbe2acf22ca13b449a99c070142f94a6551f08f4d081ef39bcb17688167` and 88/88 raw files. Earlier 51/51, 69/69 and 7/7 packet entries matched. The same historical differences are covered by Stage 1. Original captures matched HEAD. Checked the prior amendment and reversed it only in a temporary copy. All seven original planning hashes were recovered and that copy was removed.

The seven-file planning aggregate matched `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a`. The Stage 1B proposal aggregate matched `2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab`. Offline OpenSpec 2.4.1 reported spec-driven, ready, 7/9 complete and instructions to pause at blockers. The four context artifacts and previous code and evidence remain unchanged.

## Did the signal fix dispatch?

The previous desktop command returned before Windows had an interactive session. ExistingLogin then failed with 0x80070520. The new schedule waits for a zero-byte, per-run marker and checks metadata only while the guest runs. The filename uses a separate nonce from the inventory challenge. A marker alone cannot authenticate the guest. The [command](commands.md) independently checks the actual Windows token, local account SID, non-SYSTEM identity, session, administrator membership and expected shell digest.

The lead reproduced premature dispatch against a controlled unavailable session. The result was `OSError: [Errno 1312] No existing logon session`. The initial nine scheduling tests produced seven failures and one error. The marker worker reported 18 intended failed assertions in nine tests against the inert implementation. The completed tests check stale, spoofed, oversized, missing and replaced markers, extra files, directories, hard links, reparse metadata, command failure, no retries and shared deadlines. All 18 passed.

Independent native reviewers examined the new test helpers and the operation sheet before the guest ran. Security required post-disposal verification before reading data. Architecture required independent access to the owned ID even after supervisor failure. The lead kept it outside the child and parent, compared the parsed ID, and checked again in another host process. Regression independently reproduced 18 passes, 226 statements and 40 branches at 100%. Offline rehearsals with substituted management calls exercised both success and supervisor failure, including owned directory removal. They establish no guest result.

## One real run

[Sanitized observations](observations.json) record the precise command sheet, per-run XML and child input hashes. These hashes identify this execution. The next run would need new paths, challenges and ownership IDs.

| Observation | Measured result |
|---|---|
| Fresh owned guest ID | Confirmed after 1.812 s |
| Desktop management call returned | 2.531 s after start |
| Valid marker observed and inventory dispatched | 10.078 s after start |
| One ExistingLogin invocation through report | 5.078 s within 10 s |
| Total through report | 15.156 s within 20 s |
| Guest absent and staging removed | 1.578 s within 5 s |
| External disposal observation | Owned ID absent, zero guests and zero staging roots |

The supervisor received a 19-byte report. After disposal the lead checked the mapping identities, the exact marker and report pair, and the unchanged marker identity. The bounded report contained only `{"failure":"rules"}`. Strict validation raised ValueError and the host operation exited 1. The read-only command reached the section after the identity checks and WFP state command's exit check. The error report contains no independent token fields or control measurements. Do not treat the token, input protection, routes, service status, port ownership, WFP baseline or role permissions as verified. No policy, user or role changes were attempted. No WSL, endpoint probes, grants, model, Hermes or production work.

The first missing result is the native rules inventory. The rules section covered file reading, conversion to XML, layer selection, filter extraction and classification. The one failure label cannot distinguish these. Raw WFP state was confined to the disposed guest. In a separate offline Windows PowerShell test the same counting expressions produced `8/1/1/0/1` on a synthetic document with eight layers, one hard permit, one redirect and synthetic privilege flags. Malformed XML entered the rules error path. Empty and default-namespaced synthetic documents instead returned zero filter rows. None identifies the cause of the guest failure.

## Recheck offline

Use the repository Windows venv with Python 3.12.10, a unique temporary COVERAGE_FILE and the four `nexus/tests/*w1_*.py` files. Only test helpers and evidence were added. No application, public interface, API or build change.

- `python -I -B -m coverage run --branch -m unittest discover -s nexus/tests -p "test_w1_*.py"` followed by `python -I -B -m coverage report --include="*w1_marker.py,*w1_logon.py" --fail-under=100 -m` passed before and after the guest. Marker 26 statements/12 branches, logon 27/12, marker tests 91/10 and logon tests 82/6. All four individually measured 100%, zero misses. Removed the isolated coverage file. Coverage is for Python unit code. Guest operator commands and native enforcement are separate observations.
- `python -I -B -m ruff check --no-cache`, `python -I -B -m ruff format --check --no-cache` and `python -I -B -m mypy --cache-dir=NUL` with the four explicit paths passed.
- `python -I -B -m unittest discover -s nexus/tests -p test_windows_isolation.py` passed 16, the same discovery with `test_hermes_discovery.py` passed 13 without launching Hermes. `python -I -B -S -m unittest discover -s evaluation/dependencies/cache_exclusion` passed 6.
- `node --test nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs` passed 19 with zero skipped. `npm.cmd --offline --prefix nexus run lint` passed.
- `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` passed 16. `python -I -B scripts/sandbox.py` verified 178 requirements and 67 tasks. `git -c core.autocrlf=false diff --check` passed.
- With telemetry disabled, prefix both `validate rg-eval-hermes-stdio --strict` and `validate --all --strict` with `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec`. Both passed, including all 29 items. Live transport, browser and full parity suites were excluded under the no-network and no-grants scope.

## Minimum decision

A fresh one-guest authorization is required to repeat only this inventory with finer, bounded diagnostics for file existence, XML loading, layer lookup and filter counts. Retain a separately validated token/control result on rules failure. Keep raw XML, paths, exception text and identifiers out of host output. Preserve the same budgets, marker, ExistingLogin and independent cleanup. No policy or identity changes, listeners or WSL work follow. See [decision history](decisions.tsv).
