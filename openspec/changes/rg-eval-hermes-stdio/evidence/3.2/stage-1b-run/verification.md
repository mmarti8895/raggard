# Stage 1B verification | RG-EVAL-HERMES-STDIO

21 December 2026. FR-08, FR-09 and SCN-07. **Partial. W1 stopped at ExistingLogin.** No role execution or endpoint authorization. The [approved proposal](../stage-1b/proposal.md), [planning records](../stage-1b/verification.md) and [task list](../../../tasks.md) are unchanged. Tasks 3.2 and 3.3 remain open.

## E and G1

On initial-scaffolding at `6c31cae17cb10382e8db34757a5b66f2cb904322`, repeated the [recovery procedure](../stage-1b/verification.md). Raw hashes matched every entry and the exact file sets for the two planning records. Reversed the patch in a disposable copy only, restored all seven original planning hashes and removed the copy. The original Windows report hashes reproduced. All older differing paths are covered by the current 69 entries. The original evidence manifest, initial todo and five older UI captures matched HEAD. Historical trials stay historical.

| Record | Verified SHA-256 |
|---|---|
| Approved planning aggregate, 7 files | `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a` |
| 3.2 inputs, 51/51 | `c151def639c1c852664f18abceb7ae7c8b2ce2c01e7f6c5867df44b4cb0b8628` |
| Stage 1 inputs, 69/69 | `dd6f7d2e18e75b111e1a2ab089674d88991ff37285e3ab44a7fb0bb099a86f77` |
| Stage 1B proposal aggregate | `2566c3aa9e68a6ec114dcbb88a0d914a08958474922c6138b5e26022f780a5ab` |
| Stage 1B packet, 7/7 | `977ae545c4208c633fea257fc95a82bea4a9292d68a45ffb4515d943c449f534` |

OpenSpec 2.4.1 returned spec-driven, ready, 7/9. Inspected the four apply context files and relevant governance. Priority is the first incomplete prerequisite. The rehearsal cannot complete T.

## Test-first evidence

These are unit tests of the test helpers. The symbols used in the policy table exercise expected endpoint decisions offline. Native filtering, token protection and effective rights require separate observations.

| Requirement and test file | Intended failure observed | Corrected result |
|---|---|---|
| G1 Windows inventory and endpoint exceptions, `nexus/tests/test_windows_isolation.py` | Four cases against permissive stubs produced 118 failures, including 42 missing ValueErrors and unauthorized actions returning true. A JSON array of pairs also bypassed the first parser. | Strict object, exact type, unique fields, expected digest, guest, control, budget and role checks passed. |
| G1 report handling, clocks and WFP screen | 14 failures for output and clocks, then seven for accepting incomplete baselines. Adding real inventory fields initially raised incomplete inventory. | Tests reject reparse metadata, extra files, hard links, oversize, invalid budgets and unresolved policy conditions. |
| L1, `nexus/tests/test_linux_isolation.py` | Linux worker reported 29 expected failures against the empty inventory stub. An empty route table and kernel null reject row initially failed with `Expected empty kernel network table`. | 9/9 independently rerun. Validate kernel, namespaces, descriptors, capabilities, routes, idle counters, TCP tables and unavailable evidence. |
| W1 desktop timeout | Actual timeout exceeded the budget. The first watchdog test set failed three assertions and errored once for the absent callback. Extended checks gave five failures and two errors before implementation. | 16/16 Windows cases passed. The replacement verified bounded disposal on a real guest command failure. Timeout and stop races remain unit-level evidence. |

The lead owned Windows checks and all guest operations. A native Linux worker owned the Linux helper and tests. Independent architecture, security and regression reviewers examined the no-mutation operations before guest use. The initial 18-test review measured 286 statements and 92 branches at 100%. Incorporated the failed-find safeguard, token identity, native exit codes, bound TCP inventory, controlled directory checks and narrow Linux visibility checks. The [reviewed command sheet](commands.md) and [observations](observations.json) identify the exact operation inputs.

Preflight SHA-256 for `windows_isolation.py` was `a6a22e41b31092a50c52fd9783002a1794b5c6d505ff6c7a9b155ba563765888` and for its tests `9350eeeb9258ba7536bee981bcfc96be2072310eed521b4d7f72b06e730cdda4`. The [retry](retry.md) replaced that launcher. Three fresh independent reviewers checked the revised exception path, inherited handles and deadline controls. Regression independently reran the 16 Windows tests. Matched parsed Sandbox IDs exactly on the replacement. Final helper hashes, including unchanged L1 inputs, appear in [inputs.sha256](inputs.sha256).

## L1 | Trusted inventory completed, enforcement blocked

Ran the documented WSL argv via Windows Python with Ubuntu-24.04 initially stopped. Matched the prior Python 3.12, unshare and setpriv digests. Exit 0 in 3.656 s including startup, trusted reads and teardown. The 15 s Linux watchdog and 20 s outer bound were not reached. No endpoint request. The whole run was shorter than the cleanup budget, with no separate cleanup timing.

The existing x86_64 WSL2 kernel 6.6.87.2 returned Landlock ABI 3. The trusted outer check saw seccomp errno support and a writable current cgroup.procs. No BPF rights can be inferred from this. The active LSM list and scoped delegation remain unknown. No nft, iptables, ip6tables or bpftool resolved on the restricted system PATH.

The helper ran as PID 1 inside a temporary private root with four changed namespace identifiers, no-new-privileges and five zero capability masks. Only idle lo was visible, with no usable routes or TCP entries. The bootstrap never raised lo. Direct IFF_UP readback remains unverified. Seccomp mode was 0. No filter was loaded under the BPF exclusion. No untrusted process, agent or MCP child was admitted. P child controls remain mandatory for any such use.

The parent reaped unshare and found no retained namespace descriptor in its own table. `wsl.exe --list --verbose` subsequently showed Ubuntu stopped before Windows launch. No distribution shutdown, configuration change or persistent root. There is no verified address, port and listen enforcement path here.

## W1 | Two failed attempts, both disposed

Used the disconnected Sandbox configuration, dedicated mappings, one synthetic challenge and the ExistingLogin management route. No network client or endpoint was exercised. Configuration hashes are per run because the staging directories differ. Settings were supplied to the launcher. No report confirmed the effective guest controls.

1. **Failed startup and cleanup limits.** Matched the owned guest at 1.860 s. The desktop manager used captured output and hit the remaining 18.14 s timeout. Python 3.10.11's Windows subprocess timeout handling calls communicate again to drain pipes. The host still listed the guest after 40 s. External recovery stopped that exact ID and checked the empty inventory. The operator process then completed its own cleanup in 0.656 s. This last interval excludes the stall. The observed behavior is consistent with an inherited pipe. The specific holding process was not identified.
2. **Failed login, passed disposal.** The operator approved one replacement. Discarded all desktop and exec streams, added an independent timer in the supervisor and kept the outer stop path. Matched the new ID at 1.594 s. Desktop activation returned at 2.141 s. The single ExistingLogin command returned `2147943712` (`0x80070520`, Windows 1312, no logon session). Desktop return did not establish login readiness. No inventory arrived. Confirmed guest and staging removal in 1.515 s. No retry remains.

Final `wsb.exe list --raw` reported an empty list. The scratch directory check returned zero matching roots. No roles, desktops for roles, jobs for roles, filter objects, grants or profiles were created. Native token launch, image and handle isolation, effective filter readback, interruption, owner loss and policy rollback remain **NOT RUN**. No privileged fallback. No Windows or Linux containment pass.

## Offline regressions and reproducibility

Run from the root. Use the existing Windows venv Python 3.12.10 with `-I -B`, coverage 7.18.0 and a unique temporary COVERAGE_FILE. Remove only that file after the report. All checks below exited 0.

- `python -I -B -m unittest discover -s nexus/tests -p "test_*isolation*.py"` passed 25. Run the same discovery under `python -I -B -m coverage run --branch -m unittest`, then `python -I -B -m coverage report --include="*linux_isolation.py,*windows_isolation.py" --fail-under=100 -m`. All four files measured 100% individually. Linux helper 45 statements/30 branches, tests 92/16. Windows helper 83/28, tests 158/26. Total 378/100 with zero misses. This measures Python units, excluding one-off host and guest operator commands.
- On those four explicit paths, `python -I -B -m ruff check --no-cache`, `python -I -B -m ruff format --check --no-cache` and `python -I -B -m mypy --cache-dir=NUL` passed. Ruff 0.17.7, mypy 1.18.2.
- `python -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py` passed 13. `python -I -B -S -m unittest discover -s evaluation/dependencies/cache_exclusion` passed 6.
- Node 24.14.0 ran `node --test nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs`. 19 passed, zero skipped. `npm.cmd --offline --prefix nexus run lint` passed.
- `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` passed 16. `python -I -B scripts/sandbox.py` passed 178 requirements and 67 tasks. `git -c core.autocrlf=false diff --check` passed.
- With telemetry disabled, use `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec` followed by `validate rg-eval-hermes-stdio --strict` and `validate --all --strict`. The change passed and all 29 items passed.

No production code, CLI, API, SDK, UI or deployment change. Full R, browser, parity, SDK, P and T integrations were excluded by the scope and restrictions on traffic, grants and agents. No inference or readiness claims. See the [decision log](decisions.tsv). The next approval must address Windows logon readiness before another W1 guest. Leave Linux binding blocked. Do not carry forward either previous Sandbox grant.
