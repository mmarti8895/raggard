# Test and disconnect a local generator

## 1.1 Authorization and baseline

RG-EVAL-CW-MODELS covers local CW-03, CW-04 and CW-08. The owner approved the portable CPU runtime, Q4_K_M weights, licenses, downloads and local synthetic test API on December 19, 2026. [Bridge verification](../2026-12-20-nexus-cw-bridge/verification.md) is the sole required prerequisite.

At b02f3ca, `node --test --test-name-pattern="operator enables|model failure|disconnect interrupts" nexus/tests/connected.test.mjs` failed all three added cases. Pairing omitted the approved model ID. The unavailable model test returned 400 instead of 503. Selection before interruption returned 400 instead of 200. The UI suite had 10 passes and three new failures on missing model settings. Strict change validation passed. No production approval is inferred.

## 1.2 Implementation and regression checks

From nexus, `node --test --experimental-test-coverage tests/generator.test.mjs tests/connected.test.mjs tests/workspace.test.mjs tests/sources.test.mjs` passed 53 tests. Generator, connected server and workspace client each reached 100% lines, branches and functions. Strict OpenSpec validation passed. Coverage includes exact synthetic payload, opt-in, no redirects, alias and context mismatch, missing or oversized replies, timeout, overlap, disconnect, selection changes, close and expiry. The existing 4 KiB request cap and separate lookup deadline remain intact.

Independent engineering review asked about cancellation during a partially received body. No crash reproduced on Node 24.14.0. A retained request error listener and the new after-headers regression cover cancellation before and after headers and a successful subsequent request. A server-owned model selection version rejects stale tests. The browser also clears output when it changes selections. The probe runs independently from search. The advertised model alias is an operator assertion. Verify the actual GGUF hash before starting the runtime.

## 1.3 Live review and timing

On Windows 11 and WSL Ubuntu 24.04, run the [offline check](../../../../nexus/README.md#offline-generator-check). The locked Playwright browser was Chromium 148.0.7778.96. Each test launched the actual CPU server unprivileged in a fresh Linux network namespace with only lo. The Windows workspace used a test-only loopback relay over standard input and output to observe requests and delay delivery. The relay never synthesized a reply. The browser had no off-origin requests. This isolates the model process, not the whole Windows host.

The operator selected Qwen and saw the destination, 2,048-token context, 32-token output cap, local limits and prompt. The model received exactly one user message asking the color of a clear sky in one word. It replied “Blue” on all three layouts. Neither the pinned Git fixture cf7d96e1a4d3f6d33bf429cb44dc0ea4b386fa29 nor its search terms appeared in the request. Search retrieved gitlast and the UI checked its pinned commit after the model process and relay exited.

Use the [evidence directory](evidence/) and [desktop recording](evidence/e8ea143-desktop.webm). The suffixes below apply to desktop 1440×900, tablet 820×1024 and phone 390×844. Axe A/AA checks, no horizontal overflow, cleared pairing code and keyboard focus passed. Manual review found the old prompt and response too similar. The updated response has a green border and larger type. A successful retest followed. No claim about physical devices, other browsers or screen reader speech.

| Capture | Assertion |
| --- | --- |
| [before](evidence/7aa80be-phone-before.png), [connected](evidence/e8ea143-phone-connected.png) | The rendered answer equals the real server output. |
| empty, [focus](evidence/e8ea143-tablet-focus.png) | Search only is the default. Keyboard selection reaches Test connection with visible focus. |
| stopped, timeout | Holding delivery of a real response permits disconnect before delivery or triggers the eight-second deadline. No late answer is shown. |
| retry, [offline](evidence/e8ea143-desktop-offline.png) | Explicit retry succeeds. Stopping the process produces an actionable error and keyword search still checks a citation. |

No comparable model launcher exists on origin/develop fecd167. Five desktop attempts with a warm CPU server and prompt caching disabled measured Enter to visible reply at 224, 220, 328, 202 and 219 ms. Median 220 ms, range 202 to 328 ms, zero failures. Server computation took 125 to 187 ms per attempt, 44 prompt tokens and 2 completion tokens each. The rest includes transport, UI and observation. First tablet and phone observations were 215 and 206 ms respectively. These are local fixture observations, not a production benchmark.

## 1.4 Final gates

- `npm --prefix nexus test` passed 203/203 tests and the 100% line, branch and function thresholds. An earlier run caught a collision with the denial test's sentinel word in static UI copy. Clarifying the disclosure fixed it without changing the assertion. The final timed rerun supersedes the first 217 ms median.
- `npm --prefix nexus run lint` passed after formatting. `uvx --offline ruff check` and `uvx --offline ruff format --check` passed on the Python test fixture. There is no configured ESM build or type-check step.
- `npm --prefix nexus run browser` and `node tests/bridge-browser.mjs` (from nexus) passed all widths on the static and paired search paths.
- `openspec validate nexus-cw-models --strict`, `openspec validate --all --strict` (20/20), `python -I -B scripts/sandbox.py` (178 requirements, 60 tasks) and diff checks passed.
- [OpenAPI](../../../../nexus/workspace-openapi.json) and the [launch guide](../../../../README.md#test-a-local-chat-model) cover the optional selection and probe. No npm dependency was added. The [runtime manifest](evidence/runtime.json) pins llama.cpp b13368, Qwen GGUF revision 9217f5d and extracted Ubuntu OpenMP support. Verified upstream digests, Git LFS object hash and signed Ubuntu package metadata. This local evaluation does not qualify redistribution or production use. The portable runtime is credential-free and warns about permissive CORS. Keep it isolated. The test uses a separate network namespace. Ordinary launch requires operator isolation.
