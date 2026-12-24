# Section-index replay decision

Run 20261223-759c11f0. The local review covers only commit 759c11f0767cea9bbc04d202ec25a24908f001e6 and tree 491ffcedc9105d1870ea6347759e16fd7f31f20a. Scope section-index/v1. [Approved matrix](../../matrix.md) and [input record](inputs.md).

| Original group | Current checks | Independent review | Decision |
| --- | --- | --- | --- |
| SECTION-INDEX/1.1–1.2 | [A](checks/A.md) verified. [B](checks/B.md) Windows caps passed, Unix unavailable. | Regression and security | Open |
| SECTION-INDEX/2.1–2.2 | [C](checks/C.md) verified. [D](checks/D.md) verified. | Engineering and security | Verified locally |
| SECTION-INDEX/2.3 | [E](checks/E.md) verified. | Regression and engineering | Verified locally |
| SECTION-INDEX/3.1–3.2 | [F-WINDOWS](checks/F-WINDOWS.md) blocked at PowerShell launch. [F-LINUX](checks/F-LINUX.md) unavailable. [G](checks/G.md) regression passed after retries, independent walkthrough partial. | Independent CMD replay only | Open |

Four checks and two groups have current local proof. Keep 2.4, 3.1, 3.2, 3.3 and 3.4 open. A partial operator record cannot certify the full packet. Preserve all eight stale pilot records. No new PatchProof score was generated. Human sign-off remains pending. No release, CI, production, PostgreSQL authority or Q decision follows.

## Independent evidence

An independent engineer recomputed all 9510 initial hashes and checked the ZIP, target, parents, local comparisons and Windows prerequisites. A second reviewer confirmed all eleven [paper classifications](controls.md), with zero application credit. Security and regression review identified missing observations. Supplemental runs tested actual withheld data, invalid absent queries, prior-byte equality, exact aggregate and ranking cutoffs. Reviewers confirmed the supporting suites and supplemental evidence. The final cutoff result in C-boundary.txt answers the 999-duplicate concern. One independent reviewer reproduced the CMD walkthrough using a separately issued pair and confirmed withdrawal on the four earlier grant paths.

The [Windows input inventory](before.sha256) and [final comparison](after.sha256) both hash to 0871a9bd31c22d9e9f64a4d84944d4a52309849ff60449fac7cc530e14a809d8. The additional [tool inventory](tools-scope.sha256) was taken after identifying the PATH gaps and before the successful full rerun. It matched [the end state](tools-after.sha256). The initial comparison covers the original seven command entries. The supplemental hashes cannot establish the state of extra binaries before they were first inspected.

## Execution and disposal

Use the [approved command list](../../verification.md). Each invocation ran from the detached copy. Supplemental observations used bounded stdin-only Node probes against the existing modules. The first process wrapper was rejected by automatic approval before tests started. The lead used bounded foreground subprocesses instead. Test suites had 240 s limits, full runs and parity 480 s, browser 260 s and supplemental probes 105 s. A sandbox command discovery attempt treated windows as an executable and failed before any product action. The installed CLI takes the command directly after sandbox. The browser and parity used the existing offline workspace sandbox with network access disabled and loopback verified. No persistent policy was changed.

Only 29 expected screenshot files appeared beyond the inventoried files. Browser and parity image lists were identical. The application checkout stayed clean. No run-owned processes or reparse points were found in the final ownership check. Temporary harness profiles and parity directories had already closed. The lead withdrew the independent grant and verified its original path absent. Automatic approval rejected recursive permanent removal. The lead verified the exact test-owned parent, inventory, contents and process count, then moved only that directory to the Windows Recycle Bin. The original path was absent and exactly one matching recoverable item was present at 22:03:35 local time. No permanent erasure is claimed. No unrelated entry was changed.

## Remaining owners

The Windows operator needs an approved environment that permits PowerShell 7 while denying non-loopback traffic to every child. Repeat the full default parity walkthrough there and obtain independent UX review, including separate browser authorization. The Linux operator needs compatible existing offline tools and a non-root account for B and F-LINUX. The regression reviewer must finish the independent journey before G closes. The lead must compare the new evidence and cleanup before closing 3.4. Preserve the original planning manifest, restore only verified task marks in memory when checking it, and use new run directories. No downloads or policy relaxation.

A fresh packet reviewer confirmed the four passing checks, the five open tasks, matching inventories and the ranking cutoff fixture. The pilot checkout passed strict indexing and whole-tree validation (32/32). Planning checkout results and final custody are recorded alongside the [decision trail](decisions.tsv).
