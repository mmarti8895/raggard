# RG-EVAL-EVIDENCE-JOURNEY

Local evaluation on base `cc4dd04d3284f550206af38a1326a93bbb9369a3`. The nine [reviewed inputs](../review.sha256) matched SHA-256 `69efe75a8637573b4d7b9deb8d9072438ed53931a5b915201eb83171b1cc71bf` before work. Use the [acceptance matrix and commands U, A, B, R and G](../verification.md). See [implementation checkpoints](todo.md).

## Task observations

- [1.1](1.1/graph.md) covers both delta requirements and the eight RTM references. No production edge changed.

The independent architect verified the graph and prerequisite evidence. The regression verifier reran [1.2](1.2/comparison.md) and confirmed all controls and coverage.

[1.3](1.3/agents.md) connected the actual launchers after the unit comparisons. Independent review requested a negotiated version and exact tool list check. Both replays passed after the correction. A separate regression verifier repeated [2.1](2.1/repair.md) on Windows. A security reviewer accepted [2.2](2.2/denial.md) and the MCP correction.

[2.3](2.3/browser.md) passed a separate keyboard replay by a native regression verifier. The archived planning warning about the missing default browser cache was resolved by launching an existing matching copy. No downloads or live profile changes.

## Interruption controls

The first full comparison for 2.4 through 2.6 exited 1. The actual observations for misses, withdrawal, disconnect and recovery were all undefined. The expected values were both test keywords, [404, 404, true] for HTTP, Python and MCP refusal, transport status 0 and the original browser citation. The combined assertion was split into checks at each affected interface so the first disagreement identifies the missing observation.

The first live interruption test reached the cancelled state, then the browser child hit its 90 s bound before reporting offline recovery. The previous server close waited on connections. Explicit closure of the test server's connections and a 5 s bound allowed the focused retry to observe connection refusal. A controlled browser clock also exercised the 10 s request timeout without sleeping. The focused retry passed three widths on a reduced temporary checkout. Only the full 21-file rerun qualifies for integration.

After correction U passed 11 controls and 45 adapter tests. A passed on Windows and WSL with 25 + 4 + 16 + 1 comparisons. B passed on Windows, including three further mixed-source cases and the desktop, tablet and mobile regression. Strict validation passed. Independent security and regression reviewers requested stronger assertions. A new reviewer confirmed the following corrections on the integrated code.

- **2.4** Both `NoSuchIdentifierQWZT99` and `zinnia` returned the same generic lexical warning and no claims or evidence on HTTP, Python, stdio and all launchers. Each launcher exited 0. Browser responses contained exactly an empty evidence array. See [absent](2.4/390-empty.png) and [excluded](2.4/390-excluded.png). The next Orchid query resolved to the original line.
- **2.5** After the browser grant was withdrawn, the prior citation returned only status 403 and “Request refused.” The [notice](2.5/390-withdrawn.png) appeared with no old article. The original launchers still returned the same hit. The still-running HTTP server and its Python client returned 404 after agent withdrawal. The same stdio session listed zero tools, returned a tool error without structured evidence and wrote only five replies through EOF. Launchers exited 3. A separately approved browser pair could still open the passage.
- **2.6** Browser controls showed [cancellation](2.6/1440-cancelled.png), [timeout](2.6/1440-timeout.png) and [offline](2.6/1440-offline.png) without stale articles. The test confirmed refusal at the stopped HTTP and workspace ports. Python reported transport status 0. New processes and fresh approvals recovered the identical agent and [browser result](2.6/390-recovery.png). The final raw Git blob was byte-identical. The processes exited and the driver removed its temporary checkout.

## 3.1 Independent acceptance

**PASS after correction.** See the [combined revision and reruns](3.1/verification.md). A fresh read-only Codex reviewer followed the automated route from both guides. The reviewer reported that bare filenames in the manual prompts could resolve in the wrong directory. The guide now gives both unquoted relative paths. The reviewer checked the correction and the lead replayed both approved saves and the hit in a private directory.

The reviewer independently passed 49 transport comparisons, both Windows launchers, three browser widths and 11 comparison tests at 100% coverage. Twenty of 22 captures matched byte for byte. The two desktop interruption captures each differed by 13 pixels at a form edge. The status and results were unchanged. Sampled views and text checks showed no pairing material or private paths. No outstanding finding. Manual pairing by a separate person and assistive technology testing were not performed.

The [local claim and outstanding holds](../../../../tasks/STATUS.md) remain separate from production acceptance. The next proposal for explicit agent retrieval is `rg-eval-hermes-stdio` with a fresh narrow approval. [Catalog lifecycle](../roadmap.md) can proceed independently and is needed before automatic freshness claims.
