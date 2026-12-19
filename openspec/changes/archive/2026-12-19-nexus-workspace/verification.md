# Local workspace verification

December 18, 2026. This evaluation supports the interaction design for RG-P0-UI, RG-P0-WORKFLOW, RG-P0-RETRIEVAL and RG-P0-EVIDENCE. It does not close those product tasks. The owner requested a runnable interface. The [architecture](../../../../ARCHITECTURE.md) reserves production implementation for RG-GATE-IMPLEMENT.

## Coverage of the local change

| ID | Check | Observed result |
|---|---|---|
| 1.1 | Compare the existing [preview](../../../../docs/phase0/execution/review-ui-01/preview/README.md), PRDs, contracts and application tree | The previous client demonstrates resource onboarding, inspection, approvals and synthetic status. No live production API or tenant workspace exists. Preserved it separately. |
| 2.1 | Engine and server unit tests | Matching and missing text, rank limits, graph validation, trace attribution, private asset boundaries and launcher passed. |
| 2.2 | DOM and browser tests | Local text and file entry, disabled storage, theme persistence, keyboard commands and session reset passed. |
| 2.3 | Studio and browser tests | Drag to insert a filter, edit, save, reuse, break a connection, undo and run with a single excerpt passed. Node movement, panning, zoom and history also passed DOM tests. |
| 2.4 | Two distinct queries against a temporary Markdown source | The first answer opened its original source and execution after a later question. Search, exclusion filters and comparison passed. |
| 3.1 | Review and test matrix below | Independent local UX, architecture and QA reviews passed after corrections. |
| 3.2 | [Runbook](../../../../nexus/README.md) and [dependency execution guide](../../rg-p0-deps/execution.md) | Startup and tests reproduced. No provider call, public API, production dependency, migration or deployment. |

## Reproduction

Windows, Node 24.14.0, npm 11.9.0. The running launcher on 127.0.0.1:8766 answered a pipeline query from the guide and showed three nodes and two connections. Playwright 1.60.0 used the locally installed Chromium headless shell revision 1217 via CHROME. Its tests launched a separate server on an ephemeral port.

- `npm --prefix nexus ci --offline --ignore-scripts --no-audit --no-fund` reproduced the locked test tools from the populated cache.
- `npm --prefix nexus test` passed 17 tests. Node reported 100% lines, branches and functions in all six runtime modules including the browser code under jsdom.
- `npm --prefix nexus run lint` passed Prettier. Node syntax checks passed. These are native modules with no compile or type-check step.
- `npm --prefix nexus run browser` passed Chromium workflows at 1440×900, 820×1024 and 390×844. Inspected the 15 resulting screenshots under nexus/screenshots. Automated axe checks found no violations under the selected WCAG 2 A and AA tags through 2.2. This does not establish full conformance, assistive technology support or cross-browser compatibility.
- `openspec validate --all --strict` passed both changes. `python -I -B scripts/sandbox.py` verified 170 requirements, 42 canonical tasks and eight negative checks.

## Review findings

Independent architecture review accepted loopback isolation, bounded processing and session-local data handling for evaluation. The reviewer identified the same historical-run selection bug as QA and UX. Evidence originally opened the latest result. The corrected view passes the selected index into both inspectors. A regression failed before the correction and now passes. UX also found that the skip link changed pages and mobile drawers lost focus. The skip action now focuses the active workspace. Mobile panels take focus and return it on Escape. Both independent browser reviewers confirmed the corrections.

This is a local extraction tool. It has no production permission system, connector or node registry, PostgreSQL persistence, approval service, generative model, token accounting or reference benchmark. UI review is scoped to available operations. The graph shows recorded passage origins. Pipeline versions and reusable filter groups are session-local. Full product integration remains subject to the [backlog](../../../../tasks/backlog.yaml).
