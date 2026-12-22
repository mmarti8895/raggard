# Task 3.2 offline checkpoint · 21 December 2026

**BLOCKED** for FR-08, FR-09 and SCN-07. The first unmet requirement is a verified local model with tool support reachable inside both isolated clients. The operator confirmed there is no other available runtime and kept live testing blocked. Zero conversations, model requests, real tool events or paid usage. No turn has a verified citation.

## Recovery

On branch `initial-scaffolding` at `6c31cae17cb10382e8db34757a5b66f2cb904322`, the seven [reviewed files](../../review.sha256) reproduced `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b`. Normalize only completed task markers back to unchecked. For each sorted relative name append its UTF-8 bytes, NUL, decimal byte count, NUL and file bytes to SHA-256. The [3.1 manifest](../3.1/windows/inputs.sha256) matched `68e007e62c43def83aeec65feda514a9ca7273285beb33ea6c18e012e8a2a435` and all 46 raw inputs matched before edits. A native regression reviewer independently reproduced both checks.

| Client | Recorded P evidence | Current offline controls | T |
|---|---|---|---|
| Native Windows Sandbox | [Observations](../3.1/windows/observations.jsonl) show CLI 1.0.8, Python 3.14.9, MCP 2.3.0, 18 zero-child exits and disposal | Windows host Python 3.12.10 passed 13/13 | BLOCKED |
| WSL2 Ubuntu 24.04 | [Recheck](../3.1/recheck/verification.md) records CLI 1.0.8, Python 3.12.3, MCP 2.3.0 and removal | Python 3.12.3 passed 13/13 | BLOCKED |

Both P records show protocol 2025-06-18, read-only repository scope, `mcp__raggard__context_query`, an empty negative filter and empty fresh inventories after removal. The Windows distribution metadata says 1.0.6. The recorded CLI reported 1.0.8. Recheck the effective versions before any live use. No re-execution of P or reuse of its grants. WSL had a systemd user-session startup warning on one inventory attempt. A clean environment subsequently completed both the executable inventory and the focused controls. Linux psutil is absent from the isolated system Python. The prior disposable wheel was removed. A replacement needs a verified approved source and separate consent for acquisition or installation.

## Read-only runtime inspection

Verified the installed Windows AMDChat.exe path, server mode and owning process for 127.0.0.1 port 40080 before direct HTTP metadata reads. Used a 3 s timeout, no redirects, proxy, credentials or prompts. The executable reports 1.3.2601.0719 and the OpenAPI title identifies Adrenalin AI AMDChat 1.3.2601.719.

| Request | Observed response |
|---|---|
| GET /v1/models | 404 JSON |
| GET /openapi.json | 200 JSON. Advertises GET /models and POST /v1/chat/completions |
| GET /models | 200 JSON. The llm field reports `Qwen3-4B-Q4_K_M.gguf` |

The candidate route is `http://127.0.0.1:40080/v1/chat/completions`. No POST was sent. Its request schema lists only chat_id, messages, use_context, stream and topic_id. Context defaults on and topic selection defaults to auto. Neither explicit model selection nor tool calling is advertised. The reported llm value is insufficient to verify a selectable model ID, genuine tool events, a private context boundary or lack of fallback. The service is outside both verified environments. No AMD Chat data, topics, prompts or user settings were inspected. The checked Windows commands and restricted WSL PATH yielded no alternate server. No claim about other locations.

Keep guest networking and clipboard disabled, exclude ordinary profiles and inherited secrets, allow only reviewed inputs and disposable output. Windows guest loopback does not address the host listener. The tested WSL boundary denies even new loopback sockets. Do not bridge, enable networking, start a listener, change isolation or acquire dependencies under this checkpoint. A usable existing isolated runtime, or a separately reviewed design and authorization for a different boundary, is required first. Present the verified runtime, model ID, destination and isolation to the operator before requesting conversation approval.

## Offline checks and independent review

The [test helper](../../../../../nexus/tests/hermes_discovery.py) and [controls](../../../../../nexus/tests/test_hermes_discovery.py) are test-only. They neither establish OS containment nor run Hermes. The caller must verify the effective settings independently and supply a fresh preview. The turn guard accepts only matching runtime, model and numeric IPv4 loopback API base (root or /v1), explicit tool and budget checks, disposable profile consent, isolation and the existing grant checks. This limited helper does not authorize any endpoint.

- Before the guard, routing the proposed inputs through discovery alone in memory produced `PermissionError not raised` and 10 failed assertions. The first five tests then passed.
- Comparing returned content alone with the previous fixture equality control in memory produced `ValueError not raised` for mismatched events, 15 failures. Nine tests passed after checking the original assistant function, decoded arguments, ID, start and completion callbacks, subsequent tool message and independently expected JSON or refusal.
- Independent security and regression review reproduced a delayed replay after interruption. The new interruption test failed with `ValueError not raised`. Retiring an observed ID before checking completion fixed the replay. Independent checks with zero, one and two callbacks rejected late results and accepted a new ID. Keep the same in-memory ID set across attempts. Discard it at teardown.
- Engineering review found the default renderer could accept plain text without the installed untrusted-data wrapper. Missing rendering and byte-valued arguments and payloads produced three failing assertions. The checker now requires an explicit trusted renderer and text. The reviewer confirmed the fix. All three independent native reviewers passed the final focused checks. No gstack tool or independent live session was available.

For future authorized T use the installed Hermes chat client. Observe the original assistant function before bridge rewriting, the ordered start and completion callbacks and the corresponding tool message in one fresh turn. Compare after return because the executor catches callback exceptions. Require a single actual call and no extra actions. Use the installed `agent/tool_dispatch_helpers.py` message formatter for the expected content and the unmodified callback payload from `agent/tool_executor.py`. Reject duplicate keys, conflicting structured content, unpaired events and stale data. The offline wrapper is synthetic. Do not retain identifiers, transcripts or excerpts.

Use [original](../../../../../nexus/tests/stdio_client_integration.py) and the [matrix](../../verification.md) for a fresh independent CLI and raw Git comparison at `b072a0976c97f8f3de2cd540290a2022ac79a0f1`. Check all 21 paths, zero skips and only the agent grant. Verify docs/guide-20.md line 2, bytes [11,25), digest, exact text, claim and warning. Compare each miss to its own empty CLI result. Check the hidden and mixed selectors, withdrawal, interruption, restart, reapproval and fresh-session removal independently. Every live row remains unrun.

The installed agent defaults to three API attempts and five recovery cycles. Require one attempt, zero recovery cycles, no streaming retries, compatibility retries, automatic fallback, memory, telemetry or background work. Verify actual requests independently. Keep zero paid usage, one synthetic request at a time, 90 s per attempt and one manual retry only after correction. Preserve 20 s startup, 10 s tool wait, 5 s cleanup and existing server budgets. Unknown enforcement blocks launch.

## Reproduce from the repository root

~~~powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py
wsl.exe -d Ubuntu-24.04 -u raggard -- /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin /usr/bin/python3 -I -S -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py
& $py -I -B -S -m unittest discover -s evaluation/dependencies/cache_exclusion
node --test nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus test
~~~

All listed checks exited 0. Cache exclusion passed 6, targeted Node passed 19, full Node passed 315 with none skipped and 100% lines, functions and branches on v24.14.0. Prettier passed. The [U command](../../verification.md#commands-and-gates) with an isolated temporary coverage file and include list `*nexus_eval.py,*python_symbols.py,*stdio_query.py,*stdio_client_integration.py,*hermes_discovery.py` passed 74 tests. Coverage 7.18.0 measured 1,388 statements and 264 branches across ten modules, zero missed. Changed modules measured 54 and 128 statements, 26 branches each, 100%. Ruff 0.17.7 check and format check and mypy 1.18.2 passed for the example, integration and discovery helpers and their three test modules.

Windows `raggard.cmd query --help` exited 0 with disclosure guidance. On `nexus/example.json`, the RAGFlow requirements query exited 0 with three claims and three evidence entries. The absent engine query exited 0 with insufficient evidence, empty answer and zero claims or evidence. These are independent local checks. No browser, SDK live runs, P, T or combined Task 3.3 rerun. No application, dependency, interface or deployment changes. No README or OpenAPI changes required for internal controls.

Governance tests passed 16/16. The sandbox checker passed 178 requirements and 67 tasks. Cached OpenSpec 2.4.1 with telemetry disabled passed both strict checks, 29/29 overall. Git whitespace checks passed with line-ending warnings. No disposable Hermes process, profile, registration or fixture grant was created. Temporary coverage output was removed. No live teardown claim.

## Resume

Verify [inputs.sha256](inputs.sha256) against the supplied partial digest and hash each listed raw file. It extends the historical P manifest. Five entries changed for the two test files, results index, status and backlog. P evidence files and the planning artifacts remain untouched. The lead owns integration. Use `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec instructions apply --change rg-eval-hermes-stdio --json` with telemetry disabled. Resume 3.2 only after the isolation and model prerequisites are resolved. See the [decision trail](decisions.tsv). No final candidate exists.
