# G · Regression and independent walkthrough

SECTION-INDEX/3.1–3.2, archived 3.2, all pilot requirements. Original scope: Focused 86/86 and full 327/327 Node tests, lint, browser and governance. Windows, section-index/v1. Counts in the original label identify an older suite. [Inputs](../inputs.md) and [commands](../../../verification.md) apply.

| Command or observation | Exit and result |
| --- | --- |
| Seven-file focused node --test command | [0, 103/103](../results/focused.txt), zero skips |
| npm.cmd --offline --prefix nexus test with PYTHON explicitly set and reduced PATH | [1, 476/476](../results/full.txt), branches 99.93%, cli-tools and journey-agents below target |
| Same command using default Python resolution | [1, 476/476](../results/full-default.txt), branches 99.95%, journey-agents resolved |
| Same command with local uv and existing Python 3.12 discovery available | [0, 476/476](../results/full-tools.txt), zero skipped, 100% lines, branches and functions |
| npm.cmd --offline --prefix nexus run lint | [0, all matched](../results/lint.txt) |
| npm.cmd --offline --prefix nexus run browser | [0, three sizes](../results/browser.txt) in the offline sandbox. [29 image hashes](../results/browser.images). Inspected [desktop](../results/desktop-ask.png), [tablet](../results/tablet-ask.png) and [mobile](../results/mobile-ask.png). No pairing claim. |
| python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox | [0, 16 tests](../results/governance.txt) |
| python -I -B scripts/sandbox.py | First exit 1, Codex absent from restricted PATH. [Retry 0](../results/sandbox-path.txt) with installed Codex, nine rejection controls, 178 requirements and 67 tasks. |
| openspec validate nexus-incremental-indexing --type spec --strict and openspec validate --all --strict --json | Both exited 0 in the detached checkout, 32/32 including the active spec. The original change is archived. |
| git diff --check and git status --porcelain=v1 --untracked-files=all | Clean in the pilot copy before and after. |

The first full run passed every assertion but failed the threshold. The second removed the PYTHON override to exercise the native default. A focused cli-tools coverage probe with uv available isolated the remaining uncovered branch at the Python 3.12 readiness check. Existing project interpreter discovery on PATH after standalone Python 3.10 restored it. No suite, threshold or application edit. The full run confirmed this result. The catalog tests include short and unindexed controls, navigation and optional model boundaries with fixtures. No real provider.

The independent [CMD walkthrough](F-WINDOWS.md) checked the expected pin, blob, three terms, two misses, hidden scope and four withdrawn grants. The full cross-interface walkthrough stopped before the paired browser phase. Record the Windows regression successes separately from the incomplete independent journey.

The 128/129 file test, oversized 128 KiB grant, oversized 16 MiB companion, combined winners, 61000 ms indexing expiry, 4100 ms query refusal, 16 KiB stdio overrun and recovery are covered by the index and MCP cases. [C](C.md) adds direct Git and ranking caps and [B](B.md) covers per-file limits. No claim of a new performance benchmark. See [review and cleanup](../review.md).
