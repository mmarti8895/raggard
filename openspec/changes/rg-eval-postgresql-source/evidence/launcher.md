# Task 1.1 checkpoint

22 December 2026. Gate O only. Initial HEAD f28be323a61b50005e941f2bcc07c5a419c79f6a with existing local changes. PG01 and PG10 launcher checks passed. Tasks 3.1–3.3 remain separately gated. No database, credentials, models or providers were used.

## Reproduce the launcher boundary

From the root run the following separately using existing tools.

~~~powershell
.\raggard.cmd workspace --help
.\raggard.ps1 workspace --help
.\raggard.cmd workspace --postgres-profile lab-export
.\raggard.ps1 workspace --postgres-profile lab-export
node --test --test-name-pattern='exclusive PostgreSQL' nexus/tests/cli-workspace.test.mjs
~~~

- Help returned 0 and both private terminal runs returned 4 before grant creation. The tool's pseudo-terminal attempt failed with OS error 5, so native hidden PowerShell consoles were used for the two exit-code checks. A separate PowerShell temporary-directory test command was blocked by automatic command policy before execution. Python TemporaryDirectory then verified both actual launchers from a working directory containing spaces. Help returned 0 and redirected input returned 2. Empty directory removal verified.
- First red expected 4 for a syntactically valid unavailable alias but got 2 from the unknown-option parser. Added the exclusive alias branch before file grant and model setup. Same test passed. Invalid, mixed, duplicate, unsupported JSON, sensitive URI and redirected requests get 2. No sensitive echo. An injected protection spy observed zero calls.
- Engineering review requested that spy. UX review found the second help line lacked the executable. A new anchored assertion failed for the missing prefix and passed after correction. Both launchers display the full command. Native architecture/security and database reviewers found no dispatch or credential handling. Regression review independently confirmed the missing Unix prerequisites. The approved live-profile confirmation path remains outside this stage.

## Recheck the gates

Windows Node 24.14.0 and Python 3.10.11. Use groups U, P and G in [verification](../verification.md) for applicable files. The PostgreSQL-specific bridge and browser files belong to later tasks.

| Command or check | Observed |
|---|---|
| npm.cmd --offline --prefix nexus test | Final fixed-source run passed 427 with zero skips, 100% lines, branches and functions overall and in cli-workspace.mjs. An intermediate run overlapped a help text edit and reported 99.13% launcher lines at the closing delimiters. Discarded that run and repeated the full gate with no further edits. |
| npm.cmd --offline --prefix nexus run lint | Prettier passed. No separate Nexus typecheck or build script. |
| P CLI search, HTTP, MCP, sources unit group | 75 passed. |
| Python unittest discovery test_nexus_eval.py from nexus | 20 passed. |
| CLI example queries in P | RAGFlow complete, missing identifier insufficient_evidence. |
| node tests/collection-browser.mjs, sources-browser.mjs and bridge-browser.mjs from nexus | All three exited 0. Chromium 148.0.7778.96. |
| npm.cmd --offline --prefix nexus run browser | Existing desktop, tablet and mobile checks passed. |
| node tests/parity.mjs from nexus | Default suite passed 75 transport comparisons. Windows launchers, HTTP, Python and initialized MCP, 21-file grants, empty results, withdrawal, authorized recovery, mixed files, lifecycle and folder isolation. Chromium 1440/820/390 exercised existing citations, keyboard, cancellation and recovery. No PostgreSQL UI claim. |
| python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox | 16 passed. Verified LF planning replay from the folder review passed nine rejection cases, 178 requirements and 67 tasks. Temporary 24-file copy removed. No sandbox or VM provisioned. |
| Cached OpenSpec 2.4.1 strict change and tree | Passed, 31/31. git diff --check returned 0 with existing line-ending conversion warnings. |

## Resume safely

The original [review](../review.sha256) matched all ten files and aggregate 098920a0ea564d1b31ff4c6ef32bb13930ae67613f76403ff80d71aa88074719. Before edits all 219 [prerequisite inputs](../../rg-eval-folder-collection/evidence/inputs.sha256) matched manifest SHA-256 6fdd371f80122e3fbfe8bf55fe50e804a4b20254b486f2d483fb5f2f7c4fd3ad. The only three changed prerequisite paths are README.md, nexus/cli-workspace.mjs and nexus/tests/cli-workspace.test.mjs. [Launcher patch](launcher.patch) contains only this change relative to their verified preimages. Reverse only on disposable copies with git -c core.autocrlf=false apply --reverse and verify the original 219 entries. Preserve the working tree and original evidence. The final run manifest records the implementation and evidence.

Ubuntu-24.04 native launcher from a directory containing spaces exited 4 with “Install Node.js 24 or newer and retry.” Git 2.43.0 rejects --no-lazy-fetch. No compatible approved cache located. The temporary directory was removed. The operator subsequently authorized only the two temporary tools in the [previous tool record](../../rg-eval-catalog-lifecycle/evidence/results.md). Verified the exact archived package and binary hashes for Node 24.14.0 and Git 2.56.1 before use, without system installation. Native Unix help from a directory with spaces passed, redirected input returned 2 and a script PTY returned 4 for the valid unavailable alias. Native cli-workspace.test.mjs passed 20/20. PYTHON=python3 npm --offline run parity -- --evidence-agents passed 63 cases from nexus. Retain these temporary tools only through the final Unix regression.
