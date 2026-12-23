# Verify the local evidence journey

## Prompt A observations

On 2026-12-21 the checkout was `initial-scaffolding` at `cc4dd04d3284f550206af38a1326a93bbb9369a3`, 41 ahead of its tracking branch. Only the supplied prompt pack was untracked before planning. Windows, Node 24.14.0, npm 11.9.0, Git 2.53.0.windows.1, default Python 3.10.11 and project Python 3.12.10. Run these controls from the repository root in PowerShell.

~~~powershell
git status -sb
git rev-parse HEAD
./raggard.cmd --help
./raggard.cmd query RAGFlow --catalog nexus/example.json --source requirements --json
./raggard.cmd query '`NoSuchIdentifierQWZT99`' --catalog nexus/example.json --source engine --json
./raggard.cmd query orchid --catalog 'nexus/missing sample catalog.json' --repository --json
~~~

The first five commands exited 0. Help listed the local commands. The last command used a confirmed absent path and exited 3 with “Catalog or source unavailable. Check the current grants and files.” It demonstrated a safe refusal. The separate stream assertions and end-to-end repair are pending.

The lexical hit returned `complete`. The catalog maps `requirements` to `PRD.md`. A second call checked each returned slice against raw file bytes, counted LF before its start and matched exactly one claim by ID and text. All three digests matched `48925c839dd57228b365cc83f20a7d1e8eba7e65ce93d448fe74d91f112d0d68`.

| Evidence | Line | UTF-8 bytes, end excluded | What the line supports |
|---|---:|---|---|
| e1 | 286 | [25772,25850) | A README and release chronology reference |
| e2 | 68 | [4443,4505) | Optional separate adapter enablement |
| e3 | 94 | [8961,9027) | A conditional backend option |

These are keyword matches. They do not establish adoption. The exact identifier miss against `engine.mjs` returned `insufficient_evidence`, empty string answer, empty claims and evidence, and a no-match warning.

**Other controls.** G's 16 planning tests and sandbox passed at baseline with 178 requirements, 65 tasks and nine rejected negative controls. Offline OpenSpec 2.4.1 validated 27/27 before creation. The [planning record](todo.md) covers final checks. No implementation test has passed by virtue of these results.

**BLOCKED for live browser acceptance.** Installed Playwright 1.60.0 expects Chromium headless shell revision 1223, version 148.0.7778.96. Its default Windows cache was absent and no `CHROME` or alternate browser cache was configured. Check again per host. Use a verified matching executable or obtain separate download consent. No installation, profile edit or browser run in A. **NOT RUN** for the proposed suite, OS matrix, model, Hermes and production experiments. No product files changed. An older browser run cannot verify the proposed journey.

## Acceptance matrix for Prompt B

Use the [fixture and limits](design.md) in a private temporary directory containing spaces. Save a manifest of relative paths, commit, blob digests and approved selection for each audience. Preserve the demonstration as a public test case for card 10. Keep its queries out of the held-out score.

For each keyword Q use the actual launcher with `query Q --catalog "…/agent catalog.json" --repository --json`. POST `{"query":"orchid","scope":"repository"}` with Q substituted to `/eval/v1/query` on the assigned loopback port. Supply the ephemeral bearer and JSON content type. Call `nexus_eval.query(Q, scope="repository", port=port)` against that server. Initialize stdio at `2025-06-18`, send initialized, list tools and call only `context_query` with the same object. Require protocol-only stdout. In the paired browser type Q and press Enter. Compare authorized outcomes as follows.

| Task and input | Launcher | HTTP / Python | MCP | Browser | Required observation |
|---|---|---|---|---|---|
| 1.2 altered comparison | Use deterministic unit records | Shift one range or commit | Remove one observation | Omit citation open | Each negative control fails by field and interface. Correct unit control passes. Repeat with real observations at 2.3 and 3.1. |
| 1.3, 2.3 `orchid` | Exit 0, one JSON value | 200 / returned object | Both result forms equal HTTP | Check citation, then Hide citation | One lexical hit, exact line 2, [11,25), full pin and hash. Claim links only that evidence. |
| 2.4 bare `NoSuchIdentifierQWZT99`, then `zinnia` from excluded `outside.md` | Exit 0 each | 200 / empty result | Successful empty results | No matches, prior excerpts gone | Empty answer and lists, useful retry, no indication of hidden material. Repeat hit. |
| 2.2 hidden ID | Replace repository flag with `--source hidden`, exit 3 | Replace scope with `"source_ids":["hidden"]`, 404 / NexusError.status 404 | Tool error, no structured result | No agent ID control. Verify browser access cannot enable this call. | Generic unavailable response, no source metadata. Positive control still works. |
| 2.2 mixed selectors | Both flags, exit 2 | Both fields, 422 / 422 | Tool error | No selector combination available | No wider query. Separately verify missing bearer 401 and browser Origin 403 directly against HTTP. |
| 2.5 agent catalog withdrawn after success | Exit 3 | Same running server 404 / 404 | Same session lists no tools and refuses old call | Still opens valid citation | No reused result. Browser cannot restore the agent grant. |
| 2.5 browser grant withdrawn after hit | Exit 0 | 200 / unchanged | Unchanged success | Check prior citation before another search, 403 and restart guidance | No fresh excerpt from revoked grant. Agent still works. |
| 2.1 absent file, then original approved path | Exit 3, no stdout, then 0 | Keep healthy server as control | Keep healthy session as control | Grant unaffected | No prompts, fallback, file creation or leaked path. A missing startup catalog precedes HTTP binding or MCP negotiation. |
| 2.6 stop owned service or cancel bounded wait | Help remains usable | Connection failure / status 0 for transport failure | EOF, no cached tool result | Show connection failure and recovery | Record interruption separately from no match. Close processes, start fresh, verify pin and repeat hit. |

Classify timeouts by the observed deadline. A query may mask unavailability with the same public denial. Never infer stale, forbidden or missing from that code alone. No automatic retries. Test readiness signals, controlled timer expiry and cancellation without sleeps. No partial response is a valid hit. Streaming, pagination, model selection and privileged agent writes do not apply to this bounded keyword operation.

## Replay the operator path

The guides must show how to prepare the disposable checkout and reviewed pairs without JSON. From the root, with the synthetic checkout and private output directory prepared, preview `catalog --repo "../Orchid lab/checkout" --include docs --indexed` using the relevant launcher. Review all 21 files and the full commit. Repeat with `--commit` set to that reviewed value and `--output` set to a fresh private path. Repeat the review independently for the browser. Cancel on drift. Use the first pair only for agents. Use the second only for the browser.

~~~powershell
.\raggard.ps1 query orchid --catalog "..\Orchid lab\agent catalog.json" --repository --json
.\raggard.cmd query orchid --catalog "..\Orchid lab\agent catalog.json" --repository --json
node nexus/connect.mjs "..\Orchid lab\browser catalog.json"
~~~

~~~sh
./raggard query orchid --catalog "../Orchid lab/agent catalog.json" --repository --json
node nexus/connect.mjs "../Orchid lab/browser catalog.json"
~~~

Use a private interactive terminal for pairing. Never record the code. Check the scope and pin against the preview. Explain that the session uses local keyword search with no model destination. Open the citation and compare it to the pinned file. Try the two misses. In another terminal try a missing agent path, use `query --help`, check the original approved pair and retry. If the pair is gone, stop and require a fresh reviewed selection. Never infer approval from browser imports. Select Close session and confirm further session access is denied. The manual `connect.mjs` process keeps listening after session closure. Stop it with Ctrl+C in its terminal, then confirm the port is closed. Automation must explicitly close its owned server in cleanup, including failure paths.

## Commands and review gates

Run at repository root with approved local tools. Use `npm.cmd` on Windows. U and A below describe proposed tests. Verify that the named cases actually ran. Existing parity does not recognize the proposed agents-only switch. A zero exit without the new observations fails the gate.

- **U**. Run `node --test nexus/tests/evidence-journey.test.mjs` and `node --test nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs nexus/tests/connected.test.mjs`. Use the actual fixtures for integration and deterministic doubles for unit boundaries.
- **A**. Run `npm --prefix nexus run parity -- --evidence-agents` for the proposed test-only subset without Chromium. Reuse the same cases as full parity. Exercise the root wrappers on their own OS from a second caller directory with spaces and closed stdin. Check `--help`, stdout, stderr and exit status. On Windows repeat `powershell.exe -NoProfile -File nexus/tests/cli-windows.ps1` and `pwsh.exe -NoProfile -File nexus/tests/cli-windows.ps1`. No product flag.
- **B**. Run `npm --prefix nexus run parity` and `npm --prefix nexus run browser` with the locked browser. Require the new indexed journey in full parity. Test 1440×900, 820×1024 and 390×844. Capture redacted rendered views of hit, opened citation, empty, withdrawal and recovery. Verify labels, tab order, Enter, visible focus and return, announced status, loading, contrast, text cues, overflow, axe findings, page errors and unexpected requests. Inspect screenshots manually. Browser automation alone cannot establish screen-reader usability.
- **R**. Repeat U, A and B, run `npm --prefix nexus run lint` and `npm --prefix nexus test`. Require 100% lines, branches and functions, including separate targeted unit coverage for new executable helpers if excluded by test discovery. From `nexus` use an isolated coverage file and the approved Python environment for `python -B -m coverage run --branch -m unittest discover -s tests -p "test_*.py"` and `python -B -m coverage report --include="*nexus_eval.py,*python_symbols.py" --fail-under=100`. No JS compiler, production build or OpenAPI regeneration for unchanged product contracts. Do not run held Phase 0 experiments.
- **G**. For approved task mapping changes only, run `python -B -X utf8 scripts/verify_planning.py --render-rtm` and inspect the diff. Run the following checks after edits. Use the [verification matrix](../../../docs/phase0/VERIFICATION_MATRIX.md) for environment constraints.

~~~powershell
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
$env:OPENSPEC_TELEMETRY='0'
$env:DO_NOT_TRACK='1'
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-evidence-journey --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict
git diff --check
git status -sb
~~~

**Proof packet.** For each task record the requirement and scenario, candidate revision plus digest of uncommitted inputs, tool and dependency versions, fixture and grant versions, commands, expected and actual exits, assertions, counts, deadlines observed, coverage, screenshots, changed files and review verdict. Prove the missing check first with a failing behavioral assertion, document why it failed and repeat it green. A missing binary is a blocker. A successful existing behavior needs proof only. Check security, then readability, then obtain independent review on the exact revision. Correct and rerun affected gates. Use PASS, FAIL, BLOCKED, NOT RUN or justified N/A. Preserve the first incomplete gate, residual risks and exact recovery command. Keep the reviewed inputs immutable apart from recorded task completion. No release or archive authority follows.
