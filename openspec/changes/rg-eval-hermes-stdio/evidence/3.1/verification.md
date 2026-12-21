# Task 3.1 - Isolated Hermes discovery

2026-12-21 - RG-EVAL-HERMES-STDIO - FR-09 and SCN-07 - **BLOCKED**. The first missing P evidence is a real Hermes connection and initialization. Windows stops earlier at host containment. The integration owner must repeat P on both hosts before 3.2. No model, install or ordinary profile use was authorized. No production code, public API, dependency, permission or approved plan changed.

## Checkpoint

Git base `9425d422ee45b8508e0dfc964adf2f70f5dbba2a`. The seven [planning files](../../review.sha256) matched `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b` after normalizing task markers. All 34 raw files in the [2.3 manifest](../2.3/inputs.sha256) matched before edits, including uncommitted changes. Its SHA-256 was `c342fbadb1f4a6f2a4b332eeebbd2c384cd9b6b00f821e498a27af8484a507ab`. The [partial manifest](inputs.sha256) updates only the Nexus guide, results index, backlog and status among those files. It adds the prior manifest, two test files, [plan](todo.md) and this report. Verify raw bytes before line-ending conversion. Do not carry forward any grant.

## P observations

| Check | Native Windows | WSL Ubuntu 24.04 |
|---|---|---|
| Client inventory | MSIX NousResearchInc.HermesAgent 2026.8478.2506.0, stamp 1.0.8, Python distribution 1.0.6. No execution | Installed bundle console entry point on Linux CPython 3.12.3. `--version` exit 0, Hermes Agent v1.0.8 stable. `mcp --help` exit 0 |
| SDK | mcp and mcp-types 2.3.0 package metadata only | Imported mcp from the approved SDK mount. mcp and mcp-types 2.3.0, AnyIO 4.16.0 |
| No consent | Offline refusal passed. No client launch | Consent, isolation and grant individually omitted before launch. Each raised PermissionError without invoking the sentinel |
| Missing or malformed | NOT RUN | Missing raggard and non-mapping mcp_servers both exited 3, server not found. No specific schema explanation. Numeric args exited 1 during import before argument validation |
| Register | NOT RUN | PASS. Exact stdio command, two separate absolute arguments containing spaces and tools filter read back. No shell command string |
| Connect | BLOCKED before startup | FAIL. Correctly configured `mcp test raggard` exited 1 at tools/mcp/connection.py:18 importing psutil, then _pslinux.py:26. Missing native _psutil_linux |
| Protocol, runtime tools and cleanup | NOT RUN | BLOCKED before initialization. No observed server child to check on disconnect. No fresh runtime list after removal |
| Unregister | N/A. No profile created | PASS for configuration. Separate disposable replay removed the entry, fresh list returned [] and fresh test exited 3. Zero child processes in the namespace after this sequence |

**Mapping.** The configured include list contained only `context_query`. Installed tools/mcp/schema.py lines 164-188 suggest `mcp__raggard__context_query`. Neither that alias nor the illustrative single-underscore spelling in the plan was observed. The [prior SDK result](../2.2/verification.md) supplies comparison values only. P still requires a negotiated `2025-06-18`, the actual namespaced alias, one authorized server tool, `readOnlyHint: true`, repository scope and absence of unauthorized tools. Configuration readback proves none of those runtime properties.

## Isolation and recovery

**Windows.** The WindowsApps execution alias maps to the package's `app/resources/agent-payload/bin/hermes.exe`. Independent inspection of AppxManifest.xml lines 24-35 and 62-67 found full trust, unvirtualized resources and disabled filesystem and registry virtualization. Startup can perform launcher maintenance before dispatch. Home redirection alone cannot prove containment. No usable pre-provisioned Windows Sandbox, isolated Windows VM or equivalent runtime was found. Supply an offline, disposable native Windows environment with the working client and SDK, no shared home, credentials, host drives or external network. Verify those controls before running the CLI.

**Linux.** No native Hermes launcher was found in the available environments. The installed package's actual Python console entry point was used from a read-only mount. This tests that CLI with Linux Python, leaving compatibility with a complete Linux installation open. The installed psutil 7.2.2 bundle supplies only the Windows extension. The Linux system, existing evaluation environments and local package caches checked yielded no compatible Linux extension. Supply a working offline Linux environment with native psutil for the target interpreter, or separately authorize provisioning in a disposable environment. Other missing modules may surface. Do not replace native code with a stub or treat independent SDK success as P.

**Before launch.** The first containment preflight detected residual capabilities and stopped. The corrected WSL setup used a same-user namespace with private mount, network, PID and proc views, a temporary root, chroot and setpriv. Only needed runtimes, libraries, trusted test/server copies and the synthetic fixture were exposed read-only. No host home, ordinary profile, persistent memory, credential store or desktop interop was mounted. Git could see the synthetic checkout. The agent grant selected only its 21 docs. Effective, permitted, ambient and inheritable capability masks were zero, NoNewPrivs was 1 and inherited extra descriptors were closed. Only down loopback was visible. Seccomp denied network operations and a local connection probe returned EPERM. The subprocess allowlist restricted CLI child execution to the selected Node and Git. No model, provider or download was used.

The environment was rebuilt with HOME=/profile, HERMES_HOME=/profile/.hermes, HERMES_INSTALL_STATE_DIR=/state, cwd=/tmp/work, isolated temporary storage, local PATH and Git configuration disabled. Lazy installs, update checks and shared metrics were disabled. HERMES_DISABLE_LAZY_INSTALLS=1, DO_NOT_TRACK=1, OTEL_SDK_DISABLED=true, PIP_NO_INDEX=1 and UV_OFFLINE=1 were set. No installers were available. The resolved Hermes home, configuration, SDK origin and working directory were checked inside the boundary. Ordinary profiles were protected by exclusion. They were never opened for comparison.

## Reproduce with current permission only

1. From the repository root run `python -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py`. The [test gate](../../../../../nexus/tests/hermes_discovery.py) accepts already measured facts. It cannot verify containment or issue permission. Obtain fresh profile and fixture consent, verify isolation above, then follow the [fixture procedure](../../../../../nexus/README.md#check-an-indexed-passage) in a private root. Preview `node nexus/cli.mjs catalog --repo "<checkout>" --include docs --indexed --json`. Check pin `b072a0976c97f8f3de2cd540290a2022ac79a0f1`, exactly docs/guide-00.md through docs/guide-20.md, all four skip counts zero and outside.md absent. Save a new agent catalog and its own .keywords index after review. The S1 original control matched CLI claim bytes and all IDs to the preview. Never borrow a browser grant.
2. Inside a verified disposable environment only, start with the baseline settings below and no mcp_servers key. Verify no existing registration. Each invocation uses a fresh process. On WSL the equivalent of the hermes command was `python3 -I -S -B` with sys.path extended in order by /opt/native, /opt/sdk and /opt/hermes-agent. The guarded launcher selected the unique hermes console script from `importlib.metadata.distribution("hermes-agent").entry_points`, checked its value was `hermes_cli.main:main`, set sys.argv to ["hermes", *args] and called `point.load()()`. Preserve the isolation checks and child restrictions. No launcher was installed.
3. Run `hermes --version`, `hermes mcp --help` and `hermes mcp test raggard` for the missing control. In separate disposable trials test an array instead of the mcp_servers mapping and numeric args instead of the two paths. For a missing server check the resolved profile and mapping. For invalid arguments restore a two-string list. Stop on import errors and repair only in an approved runtime.
4. Write this mapping as JSON-compatible YAML to the disposable config.yaml only. Replace the example temporary root with the actual reviewed one. Use native absolute paths on Windows. The [P procedure](../../verification.md) defines the two arguments.

```json
{
  "updates": {"check": false},
  "security": {"allow_lazy_installs": false},
  "telemetry": {"shared_metrics": {"enabled": false, "send": false}},
  "mcp_servers": {
    "raggard": {
      "command": "/opt/Node lab/node",
      "args": ["/opt/server lab/nexus/stdio.mjs", "/tmp/P lab example/Orchid lab/agent catalog.json"],
      "protocol": "handshake",
      "connect_timeout": 15,
      "timeout": 10,
      "tools": {"include": ["context_query"], "prompts": false, "resources": false},
      "sampling": {"enabled": false},
      "elicitation": {"enabled": false}
    }
  }
}
```

5. Run `hermes mcp list --json` and `hermes mcp get raggard --json` (both exited 0). Check one enabled stdio registration and compare command, argument array and filter exactly. Run `hermes mcp test raggard`. If connected, inspect safe initialization diagnostics and a fresh isolated Hermes tool registry limited to raggard. Record the actual runtime mapping and schema, never infer them from list/get. The observed import failure stopped this step. Preserve the 20 s startup, 10 s request and 5 s cleanup limits. The outer process watchdogs were 40 s per CLI and 180 s for the environment. No live startup or cleanup timing claim is possible.
6. Always end the isolated session. Verify ownership and effective profile before confirming `hermes mcp remove raggard` (exit 0). Recheck list and test in new processes and repeat the runtime registry check if available. Verify owned children exit. Dispose of the temporary profile and independently end the grant. The failed connection trial lost its entire private root on teardown. The separate registration replay verified explicit removal. Host-side checks confirmed the agent files were unchanged before disposal and no P roots or owned processes remained.

## Tests and independent review

- **Red and green.** The first missing-file error was setup only. An in-memory unguarded launcher produced seven intended refusal failures. The gate then passed. Regression and isolation reviewers reproduced acceptance of incomplete or malformed skip counts. Four red subcases covered a missing key, null, Boolean and extra key. Enforcing the exact four integer zeros fixed all four. A separate reviewer checked 44 refusals with zero launches and one valid launch. Added permanent False, 1 and string regression cases for consent and isolation. Final [offline suite](../../../../../nexus/tests/test_hermes_discovery.py) passed all four tests.
- **Engineering and security.** Independent reviewers checked Windows trust declarations, available WSL runtimes, installed client filtering and name construction, and the disposable mount, environment and launch controls. The integration owner corrected residual capabilities before launch and verified exact argument and filter equality after review. No inferred alias was accepted. No ordinary profile contents were inspected. Open findings are the two host prerequisites and missing live evidence above.
- **U and regression.** [Commands and gates](../../verification.md#commands-and-gates) ran on Windows. Node targeted 19/19. Python 65/65 with branch coverage, 1,265 statements and 232 branches across ten files, zero misses. Add `*hermes_discovery.py` to the coverage include list and use --fail-under=100. Gate 18 statements and 10 branches, tests 40 and 8, all covered. Ruff check, format check and mypy passed on the example, SDK harness, discovery guard and their three test modules after correcting typing and lint issues. `npm --offline --prefix nexus run lint` and `npm --offline --prefix nexus test` passed, 315 tests, zero skipped, 100% lines, functions and branches.
- **A.** `npm --prefix nexus run parity -- --evidence-agents` exited 0 on Windows and WSL, 46 comparisons each. `npm --prefix nexus run parity` on Windows exited 0 with 49 comparisons and Chromium 1440/820/390. The independent parity fixture at `0f078b04f53d11cd9b3250b3fb01dac54f7006b2` matched docs/guide-20.md line 2, bytes [11,25), Orchid blooms. Empty, withdrawal, reconnect, separate browser and mixed-source checks passed. No parity roots remained. These synthetic regressions are separate from the P grant.
- Historical S1 and S2 inputs were checked against the previous manifest. No independent SDK run was substituted for P. Conversation T and final cross-host R remain out of scope. No production or interoperability claim follows.
- **Governance.** `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` passed 16 tests. `python -I -B scripts/sandbox.py` verified 178 requirements and 67 tasks. All 66 earlier records and the evaluation dependency were preserved. OpenSpec 2.4.1 offline with telemetry disabled passed `openspec validate rg-eval-hermes-stdio --strict` and `openspec validate --all --strict` (29/29). The apply state remains 6/9. Git diff whitespace check passed with line-ending warnings.
