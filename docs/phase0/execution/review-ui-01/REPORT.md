# RG-REVIEW-UI-01 review, fixes and UI demonstration

Completed December 13, 2026. Four concrete defects resolved: three in existing evaluation code and one in the disposable UI preview. Existing unrelated working-tree changes were preserved. Nothing was pushed, merged, deployed or published; paid evaluation remains $0.

## Findings and fixes

| Finding | Observed failure | Resolution | Verification |
|---|---|---|---|
| Unbounded wheel Tag expansion | A 15 KB synthetic wheel requested one billion tuples and raised MemoryError under a 128 MiB bound | Validate/bound cumulative expansion to 4096 before materializing declared or filename tags | New negative test and legitimate compressed-tag controls; 19 wheel tests pass |
| Empty selection disables pin checking | Explicit `{}`, `[]`, or JSON null bypassed selected metadata/artifact checks | Omission uses a sentinel; explicit documents require a nonempty package list with required pin fields | Invalid document cases reject; valid pins pass and metadata/version/hash/filename mismatches fail |
| SIGTERM orphans OAuth worker | Terminating parent left its synthetic worker alive | Mask setup signals across fork; queue parent cancellation; bound child cleanup/reap; restore handlers/mask; protect repeated signals | Eight new process tests and all 62 OAuth tests pass |
| Approval loses keyboard focus after deferred close | Immediate read saw button, later read saw MAIN | Set replacement return-focus target before dialog close | Browser reproducer, source review and settled post-fix browser read pass |

Changed executable sources: `evaluation/dependencies/wheel_artifacts/inspect_python_artifacts.py`, its test file, `evaluation/oauth/oauth_eval.py`, new `evaluation/oauth/tests/test_supervisor_signals.py`. UI retained under this report's `preview/` directory as evidence, separate from production code.

## Verification

- `python3 -B -m unittest discover -s evaluation/dependencies/wheel_artifacts -p test_inspect_python_artifacts.py -v`: **19 passed** ([log](wheel-green.log)). Pre-fix new coverage failed in seven subcases ([red](wheel-red.log)). Independent optimized run also passed.
- `TMPDIR=/tmp python3 -B -m unittest discover -s evaluation/oauth/tests -p 'test_*.py' -v`: **62 passed**, no skips ([log](oauth-full.log)). Includes eight new signal tests; earlier five-test baseline then expanded eight-test baseline preserved in worker evidence. Expanded baseline: seven failures/one pass ([red](oauth-signals-red.log)).
- `TMPDIR=/tmp python3 -B evaluation/oauth/test_memory_guard.py`: **7 passed** ([log](memory-guard.log)).
- `python3 -B scripts/verify_planning.py --self-test`: **170 requirements, 42 tasks, eight negative controls pass**, exact RTM/PRD preservation ([log](planning.log)).
- `node --check` for preview JavaScript and `git diff --check`: pass.
- Independent security review also ran 13 pure PostgreSQL observation tests and 27 network-free callback/JWT probes. Code reviewer ran 21 stdlib native-inventory tests. These auxiliary results are reviewer-observed; native/candidate execution cases were not rerun.

Initial sandbox-only OAuth suite could not create sockets and saw remapped ownership; this was not treated as a product failure. The complete suite above ran with approved escalation and synthetic outbound mocks. No real login, provider request or credentials were used.

## UI observed in a real browser

Use [preview instructions](preview/README.md). The localhost preview demonstrates resources, nodes and approvals; it does not connect or execute anything. Browser: installed gstack Chromium 158.0.8127.18; no software installed. Chrome MCP was unavailable and CUA inventory was empty. The existing browser launch required sandbox escalation.

Observed search match and empty state; status filter; table/cards; blank source-name error summary and inline error; successful draft with zero records; source pause and keyboard Escape; node detail; blank approval-reason error; approve and decline; reset; markup-like input displayed as literal text with zero image nodes. Desktop viewport 1440×1000 and mobile 390×844. Mobile document width equals viewport width; Tab stays in modal and Escape returns to Add source. Browser console reports no errors. Captured requests are only local HTML/CSS/JS assets.

First flow's empty-string `browse fill` was a CLI usage error, retained in `ui-flow-1.log`; replay `ui-flow-1b.log` uses keyboard clearing and completes. It was not counted as a product defect. Browser logs `ui-flow-1b.log` through `ui-flow-6.log` record the successful checks; `ui-approval-focus.log` records the settled pre-fix focus defect.

Screenshots: [Table](screenshots/resources-table.png), [Cards](screenshots/resources-cards.png), [Onboarding](screenshots/onboarding-review.png), [Approval](screenshots/approval-recorded.png), [Mobile](screenshots/resources-mobile.png), [Validation](screenshots/validation-mobile.png).

Design uses familiar controls, explicit sample-state labels, textual health, visible focus and actionable errors. [WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) and [GOV.UK error summaries](https://design-system.service.gov.uk/components/error-summary/) informed it. UI/UX Pro Max was not found locally and is not claimed as used. Table is the desktop recommendation for comparing source health and ownership; cards provide more space per source and work well on narrow screens. Full WCAG conformance, screen-reader coverage and cross-browser compatibility are not claimed.

## Architectural and requirement boundaries

No architecture contract or approved requirement was changed. CORE-009/CORE-011 evaluation guardrails were hardened; RIH-01/SCN-01/WF-03 have interaction illustrations only, not implemented production acceptance. [Independent review](independent-review.md) has no remaining blocker in the reviewed scope.

The checkout still has no production frontend/backend. Dependency licensing, containment, reference benchmarking and the other existing Phase 0 gates remain open. Rejected containment work was not retried. OpenSpec rg-p0-deps remains 4/17 and RG-GATE-IMPLEMENT is closed. Next project task remains unblocked RG-P0-DEPS qualification work; production UI requires gate acceptance and a separate feature plan. Prototype source is disposable and should be treated as a design reference.

Pstack principles applied: Fix Root Causes (signal lifecycle and validation boundaries), Test Behavior Not Implementation (CLI/process regressions with positive controls), and Prove It Works (independent replay and real-browser evidence).
