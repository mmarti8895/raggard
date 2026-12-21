# Local CLI verification

## 1.1  Approve local evaluation only

The owner approved all 14 tasks including the CLI names, consent-based setup and temporary grants at e0547de. Added RG-DEV-CLI under RG-GATE-ARCH and RG-DEV-LOCAL, with no production changes. Regenerated RTM. python -I -B scripts/sandbox.py passed 178 requirements, 65 tasks and nine negative controls. The installed Codex 0.178.0-alpha.5 uses codex sandbox. A temporary command adapter omitted the obsolete windows subcommand and preserved sandbox_mode=read-only.

## 1.2  Record the baseline

At e0547de on Windows with Node 24.14.0 both README examples returned validated true for POST /v1/query and POST /v1/nodes/{id}/runs. RAGFlow in nexus/example.json returned requirements lines 286, 68 and 94. Git preview of nexus/agents excluding http.mjs selected 18 files. Port 8766 was occupied. Called the unchanged nexus/server.mjs createServer on an OS-assigned loopback port and verified the page over HTTP. The CLI will use an assigned port too.

## 2.1  Launch a shared menu

Before implementation the redirected invocation test got empty output. Five Node tests now pass at 100% for cli and cli-core. In clean paths with spaces, both launchers returned 4 without Node, rejected an unexpected quoted argument containing an ampersand with 2 and showed command help. Windows ConPTY and Ubuntu 24.04 PTY both selected 1 and fetched the Raggard page over loopback without node_modules. Back, Cancel and EOF ran in the terminal tests. Remaining menu commands register with their owning tasks.

## 2.2  Report feature readiness

Red test saw Unknown command. node --test with CLI coverage passed 7 tests at 100%. Windows doctor reported installed models and both environments ready. Ubuntu seed reported both environments ready and optional model absent. The read-only probes use local package versions, isolated Python imports, offline uv discovery and local model hashes. No user catalog, network provider or installer is opened.

## 2.3  Install only on explicit consent

Before setup the redirect test returned Unknown command. Eleven CLI tests pass with 100% lines, branches and functions, including concurrent locks, conflicts, cancellation, timeout, missing child and partial output. Windows ConPTY and Ubuntu PTY ran setup then setup --checks from a different project with npm, UV and virtual environment redirects. Both first installs and both repeats passed on each OS. Compared lock bytes and directory snapshots including mtimes in the unrelated project and reused targets. Zero changes and zero repeat installs. A missing offline tarball in each disposable checkout failed with recovery instructions and released the lock.

## 3.1  Check two candidate requests

After the initial unknown command and exit 2, five validator tests passed. Windows and Linux compared both README examples with the original raggard-contract process and got identical JSON. Both direct and guided checks including separate node fields returned the two POST templates. The validator only receives bounded local request input and prints metadata. The next duplicate-key regression reproduced exit 0 on both platforms and is tracked in 3.2.

## 3.2  Bound and cancel local checks

Regression for repeated event_id changed from 0 to 2 on Windows and Ubuntu. The actual Python validator accepted a 65,536-byte UTF-8 request through the adapter on both platforms. The adapter rejected 65,537 before dispatch. Used the in-process entry point for this case because cmd.exe has a smaller command length limit. Nine behavioral tests cover malformed and unknown fields, unavailable tools, timeouts, process termination, private stdin and sanitized output. Original validator, direct and guided examples all passed.

## 4.1  Search explicit approved catalogs

Initial missing adapter and ambient Python selection failures were reproduced. Four tests compared the existing local engine and CLI over Git navigation, repository search and retrieval including statuses, hashes, lines and warnings. Windows raggard.cmd query RAGFlow --catalog nexus/example.json --source requirements returned the original passages. The prepared model also returned a complete hybrid result.

## 4.2  Preserve denials and semantic failure

Before the change invalid selection and denied IDs returned 4. Both launchers now passed live RAGFlow, no match, conflict (2), missing ID (3 with empty stdout) and the guided path. Seven tests cover limits, revocation, missing files, navigation and ranking. On Ubuntu an explicit hybrid query without the model returned 4 and no evidence. The same command with the verified Potion assets returned hybrid and line 286.

## 5.1  Pair private workspaces and close owned resources

The initial close notification test saw zero callbacks. 57 workspace, connected and source tests passed at 100% for changed modules. They cover root swaps, ACLs, grant changes, simulated expiry before and after pairing, interruption, startup failures and bounded drain. Real terminals on both platforms launched folder, Git, both and guided sessions. HTTP rejected incorrect Host or Origin, pairing replay and missing CSRF, returned the entire close response and released the port.

## 4.3  Publish reviewed Git selections

Initial missing export and a trailing directory separator both failed their tests. 12 search and catalog tests now pass at 100% including stale HEAD, interrupted hard-link publication, duplicate destinations, metadata denial, independent older catalogs and refresh with one file reused. Both terminal platforms previewed and saved 19 committed nexus/agents files with --indexed and verified the deadline query against the pin. Both also completed a guided save.

## 5.2  Use prepared hybrid search and local Qwen

Initial tests caught missing prompt flags and validation. 62 Windows CLI workspace, connected and source regressions passed with 100% changed coverage. Real Chromium through the new launcher passed desktop, tablet and phone using the verified Potion model and isolated loopback Qwen. Each first turn used 79 input and 19 output tokens. Trace checks saw no generation before Ask. The suite confirmed exact citation bytes, Stop, Retry, offline search and refusal of a withdrawn citation (409). The first port assertion used an inconclusive 250 ms timeout on Windows. Repeating with a four-second bound observed actual connection refusal on all three after Close session.

## 6.1  Publish and exercise the quick start

The README starts with the menu, setup and direct commands, keeping the existing manual examples under Advanced. Fresh Windows and Ubuntu checkouts covered both setup targets, readiness, a live query, guided and scripted catalogs, indexed search and all three root combinations. Both named check examples matched the original JSON without shell pipes. Reran the primary paths with Windows PowerShell 5.1 and the Linux launcher. PowerShell users have a dedicated .ps1 entry because a .cmd file can receive split arguments from PowerShell.

## Live evidence

The [terminal transcript](evidence/terminal.txt) shows the menu, a guided answer, a refused request and a successful retry. The [desktop walkthrough](evidence/desktop.webm) is the actual Chromium session launched from the new command. It uses disposable Git data and release notes. The pairing form was submitted and cleared in the same browser operation. No terminal pairing output is recorded.

| Review point | Evidence |
| --- | --- |
| Existing two-source driver | [Baseline answer](evidence/baseline.png) |
| Review before indexing | [Confirmation](evidence/desktop-confirm.png) |
| First answer with two citations | [Desktop](evidence/desktop-checked.png) · [Tablet](evidence/tablet-checked.png) · [Phone](evidence/phone-checked.png) |
| Withdraw a file and retry with the remaining access | [Withdrawal](evidence/desktop-withdrawn.png) · [Recovery](evidence/desktop-retry.png) |

Ran `node tests/journey-browser.mjs --quick` from Nexus with the prepared isolated Qwen runtime and hybrid retrieval. Repeated with a disposable harness that replaced the fixture's in-process server with a ConPTY launch of `raggard.cmd workspace --repo CHECKOUT --folder NOTES --retrieval hybrid --model-port PORT`. Kept the existing browser assertions. The runtime verified its pinned model and loopback-only network namespace. This was the file-backed flow without PostgreSQL.

The CLI journey passed at 1440 × 900, 820 × 1024 and 390 × 844. Chromium reported no page errors, off-origin requests, horizontal overflow or violations in the driver's axe checks. Enter, visible keyboard focus and click operations worked. Checked both line 2 citations against Git and folder versions. Each follow-up used 109 input and 19 output tokens. After Stop, Retry could preview with the generator offline. Withdrawal invalidated the old citation, cleared its excerpts and kept the remaining Git evidence usable. These automated checks do not establish full screen-reader accessibility.

## Command comparison

Windows, Node 24.14.0. Alternated the original direct server and catalog calls from the e0547de baseline with the checkout command three times on the same host. Used an assigned port for both browser paths, stopped each owned server and checked the same local page. Queried `RAGFlow` against `requirements` with the same sample catalog and compared entire JSON results. All pairs matched. The original server and local catalog search logic are unchanged.

| Elapsed milliseconds from process start | Original | raggard.cmd |
| --- | --- | --- |
| Ready page, including loopback GET | 141, 141, 172 | 172, 187, 219 |
| Cited result, including JSON read | 141, 141, 125 | 187, 219, 140 |

Per direct operation the harness started one Node process on the original path, or one command shell plus one Node process on the Windows CLI path. Zero prompts, installers or additional services for these direct calls. The query starts no listener. Guided browser startup takes one choice. The sample guided query uses seven answers including the menu selection and two empty defaults. Each fresh setup target took one approval and one install, with none on repeat. These are local observations, not a performance guarantee.

## Independent review and fixes

- PowerShell could split a no-space ampersand when invoking a batch file and Windows PowerShell 5.1 could drop literal quotes. Added a direct PowerShell entry point. Ran `powershell.exe -NoProfile -File nexus/tests/cli-windows.ps1` and the equivalent with `pwsh.exe`. Both passed exact phrase, ampersand, empty argument and missing Node checks. Use the guided menu for private text. The shell can keep arguments in its own history.
- Python setup pins the environment to the checkout and rejects an enclosing Python project, including one created while waiting for consent. Help rejects incompatible JSON output. Both new tests failed before the fixes.
- Both Windows publication files inherited a single current-user access rule from the protected staging directory. Verified the actual catalog and companion with Get-Acl. Simulated failure to protect the empty directory now prevents publication. Keep catalogs in a trusted private directory with hard-link support.
- A second review reproduced invalid navigation and ranking syntax returning 3 with a missing catalog. The CLI now reuses the engine's request selection validation before reading the catalog. Real catalog permissions and index checks remain in the engine.
- OpenSpec 2.4.1 initially reported 26 of 27 items passing. Its strict archive warning concerned an existing introductory paragraph in rg-p0-deps. Put that paragraph under Purpose and compared all bytes starting at the first requirement. They are identical. No dependency approval or production status changed.

## Verification matrix

Implementation base e0547de, integrated code bae7f3b on initial-scaffolding. Windows and Ubuntu 24.04 in WSL both used Node 24.14.0 and uv 0.11.2. The Windows qualification environment used Python 3.12.10 and the isolated Ubuntu checkout used Python 3.12.3. No new runtime libraries or changed dependency locks.

| Verification | Observed result |
| --- | --- |
| `npm --prefix nexus test` and `npm --prefix nexus run lint` | Exit 0 on Windows. 303 passed, zero failed, 100% lines, branches and functions. Prettier passed. |
| Focused Node command below | Exit 0 on both systems. 54 tests passed, zero failed. 100% lines, branches and functions including the CLI test files. Shell launchers were exercised directly. |
| `npm --prefix nexus run browser` | Exit 0 on desktop, tablet and mobile. |
| `npm --prefix nexus run parity` and `npm --prefix nexus run parity -- --semantic` | Exit 0. HTTP, MCP and Python agreed. Chromium confirmed the allowed citation and excluded keyword. Covered mixed Git and folder withdrawal and hybrid repository lookup. |
| [Foundation reproduction commands](../../rg-p0-foundation/qualification.md#reproduce) | All nine exited 0. Frozen sync, lock check, Ruff lint and format, mypy and contract export passed. 79 tests and 41 subtests passed. 691 statements, 130 branches, none missed. Built raggard-0.1.0.dev0-py3-none-any.whl. |
| `python -I -B scripts/sandbox.py` | Exit 0. 178 requirements, 65 tasks, nine negative controls and exact RTM. |
| `openspec validate rg-local-cli --strict` and `openspec validate --all --strict` | Exit 0. All 27 items passed. |
| `git diff --check e0547de` | Exit 0. |

```sh
node --test --experimental-test-coverage --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 --test-coverage-exclude="**/node_modules/**" --test-coverage-include="**/cli*.mjs" nexus/tests/cli*.test.mjs
```

Local component scope only. The real browser journey and full Nexus suite ran on Windows. Linux verification used WSL with independent checkout files and dependencies. No hosted model, production service or release action was exercised. Expiry was exercised with controlled time. A forced OS kill or power loss can leave temporary files requiring inspection. No new production claim or remote approval follows from this evidence.

## 6.2  Complete independent review and regression gates

All scoped findings resolved and retested through bae7f3b. The verification matrix and live evidence above record the commands, outputs and limitations. The local component is verified. Release gates, grants for existing clients and API contracts remain unchanged.
