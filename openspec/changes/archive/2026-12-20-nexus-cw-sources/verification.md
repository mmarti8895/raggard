# Local source verification

RG-EVAL-CW-SOURCES covers CW-01, CW-04, CW-06 and CW-08. On December 19, 2026 the owner approved the read-only local Git and folder connectors, API, versioned grants and private index after [bridge verification](../2026-12-20-nexus-cw-bridge/verification.md). Production and generative inference remain separate.

## Task 1.1

At 5830cfe, `node --test nexus/tests/sources.test.mjs` failed all three scenarios at the old catalog boundary with "Expected a principal and sources." The existing indexed onboarding command on the new checkout rejected 150 files with a maximum of 128. The folder failed Git discovery. The original passages function rejected the 1,001-line fixture at 1,000 passages. Three new browser-client tests found search enabled before confirmation. Existing bridge tests remained green. These are the starting points for the combined HTTP, source, ranking and client regressions.

## Task 1.2

At 79aba03 the 56 focused tests passed. New scanner, section, grant and browser modules reached 100% line, function and branch coverage. Coverage includes changed grants, root identity, duplicate names, nested ignores, stale citations, large files and bounded aggregate winners. The in-memory draft is separate from the last verified revision. Refresh prunes changed and removed files from permitted search even if indexing is cancelled. Each selected file is checked again before showing evidence.

## Task 1.3 and CW-08

Run `cd nexus` then `node tests/sources-browser.mjs --timings` on Windows with the locked packages and Playwright Chromium installed. At b32d365 Chromium 148.0.7778.96 used the actual loopback server and workers with synthetic content on disk, no model, no intercepted replies and no outbound requests. The test held the second refresh batch for cancellation and edited a file before a separate batch to force real drift. It used a Windows file lock and a junction. These are browser viewport checks, not physical device or screen-reader certification.

The [captures](evidence/) use the revision and desktop (1440×900), tablet (820×1024) or phone (390×844) prefix. This assertion key applies to each width. All 30 final states passed the axe WCAG A/AA tag selection, page-width, empty pairing field and excluded-text checks. Manual review covered label clarity, keyboard focus, status text and reading order.

| Suffix | Observed result |
| --- | --- |
| before, preview | [Before](evidence/79aba03-phone-before.png) a dense line split across rows. [After](evidence/b32d365-phone-preview.png) seven counts stay grouped with their labels. The unit check initially found zero groups. Review files distinguishes three README names. |
| empty | Search disabled until confirmation. Preview and Index files take focus in order and Enter activates them. |
| checked | [Tablet](evidence/b32d365-tablet-checked.png) opens notes/z.txt line 1,001 at UTF-8 bytes [14000, 14025). Hiding and reopening the same result returned the identical citation including ID, text and version. |
| focus | Tab and Enter opened checkout/z/README.md line 2 at cf7d96e1a4d3f6d33bf429cb44dc0ea4b386fa29. Focus returns to the result after dismissal. |
| denied | Withdrawing c.md cleared the matching result and repeating the search returned no match. |
| progress, stopped | 128 files processed, then cancellation preserved the previous revision with revoked or changed files excluded. |
| failed | Changing a.md again during refresh withheld the draft and offered retry. |
| retry, rechecked | [Recovery](evidence/b32d365-desktop-retry.png) indexed 154, reused 153, found the latest a.md, missed deleted b.md and reopened the final line of z.txt on the new folder version. Closing cleared results. |

The initial 150 Git files plus six eligible folder files totaled 17,426 bytes. One each of ignore rules, ignored text, binary, private, unreadable and linked content was omitted. The probe originally mistook a fully reused batch for the last batch. It now counts dispatches per preview.

There is no comparable launcher on origin/develop at fecd167. Five fresh desktop fixtures on this host measured Enter on confirmation to visible Index ready, followed by an actual last-file citation check. Times were 818, 831, 1328, 812 and 828 ms, median 828 ms, worst 1328 ms, zero failures. Single tablet and phone observations were 825 and 826 ms. No speedup or production throughput claim.

## Task 1.4 and independent review

The [desktop recording](evidence/b32d365-desktop.webm) shows a separate run with the base synthetic fixture, both real citations and close. Pairing was submitted and cleared in one browser action before paint. No cancellation barrier or file lock was used for this recording. Interaction changes await owner review before merge.

Independent Codex review raised four lifecycle issues. The integrated implementation checks selected folder identity, file and ignore metadata at handoff, numbers root labels, handles unreadable nested directories and clears state on an expiry timer. A second review requested proof of identical citation reopening and earlier enforcement of the serialized index bound. The new transfer test first received 200 instead of 409 and a rejected draft retained sections. Both passed after the worker started checking remaining bytes before transfer and the parent dropped failed sections. The final aggregate check also includes metadata and reused sections. The cap is on serialized data, not peak process memory. Self-review checked current grants, exclusions, failure paths, keyboard return and compatibility with existing catalogs.

| Check | Observed on the integrated change |
| --- | --- |
| `npm --prefix nexus test` | 184 passed, zero skipped or failed. Node test coverage 100% lines, branches and functions. |
| `npm --prefix nexus run lint` | Passed after normalizing two files with the pinned Prettier. Native JavaScript modules have no configured compile, type-check or build step. |
| `npm --prefix nexus run browser` | Offline desktop, tablet and mobile passed. |
| `cd nexus` then `node tests/bridge-browser.mjs` | Existing connected catalog and citation regression passed at all three widths. |
| `npm --prefix nexus run parity` | HTTP, MCP and Python agreed on 25 + 4 selection and retrieval cases and 14 repository cases. |
| [Launcher example](../../../../README.md#search-a-folder-or-a-whole-git-checkout) and [OpenAPI](../../../../nexus/workspace-openapi.json) | Direct local smoke check using nexus/agents indexed 15 files and found remainingBytes in sources.mjs at lines 172 and 165. A separate shape check resolved local references and checked JSON request and success response fields on all nine routes. |
| `openspec validate nexus-cw-sources --strict` and `openspec validate --all --strict` | Change valid, all 20 items passed. |
| `python -I -B scripts/sandbox.py` | Passed, 178 requirements and 60 tasks, acyclic graph and preserved PRDs. |

Use a private single-operator host. Only reviewed UTF-8 source types are eligible. Pattern exclusions are incomplete by nature. Preview reads input to determine eligibility. Refresh is manual. Neither withdrawal nor expiry can recall text already delivered. No new dependency, production connector, hosted transfer, model, publishing or release authorization was introduced.
