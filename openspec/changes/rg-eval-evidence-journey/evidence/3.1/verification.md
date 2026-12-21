# 3.1 Combined local evaluation

Verified on 2026-12-21 against base `cc4dd04d3284f550206af38a1326a93bbb9369a3` plus the workspace files in [inputs.sha256](inputs.sha256). Manifest SHA-256 `19bb02ef3a48442485b78ba4bd4d5aaf92c9f06b1d7672ffe1f03531c6d1da65` covers both guides, the parity driver, the comparison helper and tests, and the unchanged lockfile. Hash the raw working files before line-ending conversion. Other changes cover this evidence directory, task checkboxes, `tasks/STATUS.md`, `tasks/backlog.yaml`, `tasks/dependencies.yaml` and the regenerated `docs/traceability/RTM.md`. No product, dependency or interface changes.

## Repeat the checks

Run [U, A, B, R and G](../../verification.md#commands-and-review-gates) in the specified directories. Use [the helper coverage command](../1.2/comparison.md) too. The [two host profiles and grant manifests](../1.3/agents.md) apply to all final runs. The Windows browser processes used an existing local browser cache via process-scoped `PLAYWRIGHT_BROWSERS_PATH`. Check Playwright 1.60.0 and headless shell 1223 (148.0.7778.96) before starting B. The default cache was absent. No install or profile change. The lockfile pins axe-core 4.10.3, jsdom 27.4.0 and Prettier 3.6.2.

All final commands expected and returned exit 0. Individual deliberate refusals have their own expected statuses.

| Gate | Observed result |
|---|---|
| U | 11 comparison controls and 45 adapter tests passed. Helper lines, branches and functions each 100%. |
| A | 46 HTTP, Python and MCP comparisons on each host (25 + 4 + 16 + 1), plus each native launcher. Both Windows PowerShell and PowerShell 7 wrapper suites passed. |
| B | Windows full parity passed 49 comparisons including three mixed cases. Chromium checked the indexed citation at 1440, 820 and 390 pixels. Separate browser regression passed desktop, tablet and mobile. |
| R | Nexus lint passed. 314 Node tests passed with zero skips and 100% reported lines, branches and functions. Python 3.10.11 with coverage.py 7.16.2 passed 24 tests and 100% of the selected module statements and branches. The integration driver runs separately from unit coverage. |
| G | 16 planning tests passed. Sandbox accepted 178 requirements and 66 tasks and rejected nine negative controls. Offline OpenSpec 2.4.1 passed the change and all 28 items strictly. Git diff check passed with local line-ending warnings. |

## Scenario coverage

The [approved tasks](../../tasks.md) map both [requirements](../../specs/nexus-agent-eval/spec.md) and eight requirement references to these checks.

| Scenario | Proof |
|---|---|
| Reject a misleading comparison | U, [1.2](../1.2/comparison.md) |
| Inspect a verified match | A and B, [1.3](../1.3/agents.md) and [2.3](../2.3/browser.md) |
| Explain a genuine miss | A and B, [2.4](../results.md#interruption-controls) |
| Withhold unapproved evidence | A, [2.2](../2.2/denial.md) |
| Recheck each grant | A and B, [2.5](../results.md#interruption-controls) |
| Repair a missing catalog | A, [2.1](../2.1/repair.md) |
| Recover after interruption | A and B, [2.6](../results.md#interruption-controls) |

The launcher deadline was 20 s, the browser child deadline 90 s and the server close bound 5 s. Advancing the controlled browser clock by 10,001 ms crossed the 10 s search deadline. These are test limits, not measured latency. The two 21-file approvals were ephemeral. The [first-run guide](../../../../../nexus/README.md#check-an-indexed-passage) builds a distinct history at `b072a0976c97f8f3de2cd540290a2022ac79a0f1`. In a fresh private directory PowerShell 7 ran its fixture command, checked the 25-byte blob, previewed both lists and saved both documented paths using explicit commit and output arguments. The agent query returned the pinned passage.

## Limits

No open local acceptance failure. Reproduce a failure with the same gate, preserve the first failed assertion and rerun the full parity command after repair. Never reuse withdrawn files. The public example is excluded from held-out scoring. Screen-reader operation, other browser engines, native Linux desktop and live Hermes were not tested. Production builds, OpenAPI generation and migrations are inapplicable to this test and documentation change. All 15 [Phase 0 parent holds](../../../../../docs/phase0/PRODUCTION_READINESS.md) remain. No production credit.
