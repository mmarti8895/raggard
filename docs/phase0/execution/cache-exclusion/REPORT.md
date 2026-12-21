# Cache and recursive model exclusion in the local checkout

RG-P0-DEPS-CACHE-EXCLUSION • 2026-12-21 • [3.1](../../../../openspec/changes/rg-p0-deps/tasks.md) after 1.1 • CORE-009, CORE-011, CORE-012 and HUB-024

**The local inputs passed the static check. Tasks 3.1 and 3.2 remain open.** The dependency reviewer checked the local paths at `8020d3a01d52d2e1a7586e059e9ecc52b8fcbc1e` under the [permitted scope](../containment-scope-06/REPORT.md). The [prior host rejection](../resume-05/cache-keys-host-block.json) stands. No candidate package, application, fixture, worker, model or provider ran.

[ADR 0009](../../../adr/0009-postgresql-only.md) keeps DSPy and its required DiskCache dependency out of the selected profile. Removing DiskCache alone would violate DSPy's dependency contract. Switching off response caching leaves [untested callers and retained references](../cache-24/REPORT.md). Keep both distributions outside the local application and retain the separate PRD comparison. A substitute cache would require a supported integration and new qualification. No replacement, lock change or security exception was needed here.

## Paths reviewed

| Path | Static evidence |
| --- | --- |
| CLI and setup | The three `raggard` launchers select `nexus/cli.mjs`. [Setup](../../../../nexus/cli-setup.mjs) uses npm ci with scripts disabled or frozen uv sync with the qualification extra. The root uv lock contains 26 package records. The npm lock contains 53 records including its root. The separate PostgreSQL qualification lock contains 60 pinned distributions. None names DSPy, DiskCache or RLM. |
| Validation and Python | [Request checks](../../../../nexus/cli-check.mjs) select [the v1 CLI](../../../../src/raggard/v1/cli.py), which validates input and prints operation metadata. [Python retrieval](../../../../nexus/nexus_eval.py) sends a loopback HTTP request. [Navigation](../../../../nexus/agents/navigation.mjs) uses the isolated Python syntax helper or the JavaScript parser. |
| Browser, HTTP and MCP | `nexus/start.mjs` serves the static browser. `http.mjs` and `stdio.mjs` use [catalog retrieval](../../../../nexus/agents/query.mjs). It reuses indexed counts after a digest match. [Potion](../../../../nexus/agents/potion.mjs) stores model assets and loads the tokenizer. These storage paths remain separate from response caching. |
| Connected chat | [The workspace](../../../../nexus/connected.mjs) defaults to [the loopback generator](../../../../nexus/agents/generator.mjs). The connection probe and [a reviewed question](../../../../nexus/agents/conversation.mjs) are separate calls. Each default completion checks model metadata and authority before one chat POST. No recursive model dispatch was found in this path. |

## Reproduce

Run the [guard](../../../../evaluation/dependencies/cache_exclusion/test_cache_exclusion.py) in a clean checkout with CPython 3.12.10. The first command uses only the standard library. The remaining checks use the existing development environment.

```powershell
$dir = 'evaluation/dependencies/cache_exclusion'
python -I -S -B -m unittest discover -s $dir -v
python -I -B -m coverage run --branch --source=$dir -m unittest discover -s $dir
python -I -B -m coverage report -m --fail-under=100
ruff check $dir
ruff format --check $dir
mypy $dir
$env:OPENSPEC_TELEMETRY = '0'
openspec.cmd validate rg-p0-deps --strict
```

The first test run caught 14 failures against empty checks. Further regressions distinguish the `/eval` route from Python execution and cover escaped names, computed imports and response cache switches. Six tests passed on Windows. Coverage 7.18.0 measured 81 statements and 36 branches at 100%. Ruff 0.17.7 lint and format, mypy 1.18.2 and strict OpenSpec validation passed.

The guard checked 69 files across the three launchers, six dependency inputs, 14 Python files, 44 JavaScript modules and two HTML pages. It reads parsed TOML and JSON, Python syntax trees and text. It fails on missing required files, excluded names and selected dynamic loaders. Review matches before changing the policy. A textual match can be incidental.

This regression check does not establish runtime containment. It excludes test trees, installed packages, historical locks and evaluation code. Computed names, unrecognized loaders, third-party internals, substituted host executables, injected callbacks and external processes remain unverified. No deployment or image content follows from this result.

## Next security decision

A safety reviewer must define an independently permitted executable qualification scope for 3.1. Preserve the rejection and keep product response caching and recursion disabled. For 3.2, the [guest preflight](../distribution/worker.md) verified the guest image and package list against signed checksums. Its unprivileged identity lacked KVM access and cgroup delegation. The hypervisor closure, controller, worker, deployment-specific boundary and approved host controls still need review. Require actual allowed and denied cases, inherited budgets, cancellation and cleanup before enabling workers under [SECURITY.md](../../../../SECURITY.md).

## Integrated check

The first Windows and WSL runs in the working checkout caught two ignored screenshot capture scripts loading automation modules. The guard now skips only the top-level Nexus test and screenshot directories for these cases. A nested application directory named screenshots stays in scope. The [foundation job](../../../../.github/workflows/foundation.yml) checks the application before dependency synchronization. All six tests passed on both systems and Windows coverage remains 81 statements and 36 branches at 100%. The trigger check initially missed eight representative inputs and now covers all eleven. No hosted result is implied.
