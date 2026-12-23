# Offline application evidence

Use the [verification commands](../verification.md). U runs node --test nexus/tests/postgres.test.mjs with actual loopback requests. Each G unit result below ran npm.cmd --offline --prefix nexus test with all three existing 100% thresholds. Each recorded G pass includes formatting and both strict OpenSpec validations. See [launcher](launcher.md) for P and planning controls.

## 1.2

PG01 and PG09. Initial HTTP tests failed with “Expected a local catalog” and an unrelated model port error. The opt-in paired branch now excludes both, enforces the versioned command shapes and keeps the legacy contract unchanged. U passed 3. G passed 430. Security review independently exercised cookie, CSRF, Host, Origin, encoding and byte limits and requested isolated controls. Added them and replayed U, including valid padded 4096 and 4097-byte objects. Zero dispatch on refusals. All file grant properties and operations retained.

## 1.3

PG02–03. On the initial closed adapter availability was missing and UNAVAILABLE replaced DENIED. U now checks independent test and discovery decisions. G passed 433 on Windows, then native Linux G passed 434 after review fixes. Database review reproduced a count returning discovery, truthy role flags, visibility drift and foreign metadata. Tests now pin exact controls, view and column permissions. Engineering recheck found nested label drift. Red returned no DENIED, deep pinning fixed it. Targeted gate replay passed 8/8 and 100% lines, branches and functions for both touched modules. Strict validations passed.

## 2.1

PG03–04. Preview initially returned no sample or approval controls. A fourth sampled row after reselection produced no LIMIT. Implemented a reader-owned cumulative limit and verified sample delivery, cap checks and opaque one-use review. G passed 439. Independent security review reproduced changed permissions, late edits, malformed worker output and a read of an excluded property. New failing assertions lacked DENIED. Pin and recheck the rights, select individual attributes, independently reconstruct samples and typed records and reobserve before publication. Targeted gate replay passed 14/14, 100% on both modules plus both strict validations.

## 2.2

PG05. Initial 1-hit and 2-hit queries returned no hits property. G passed 444 after scoped indexing. Independently compared five original field slices, including Orchid at [7,14), ties and an exact miss. Engineering review reproduced a released result after late role loss, stale handles and invalid input triggering two reads. Regression saw 5 calls instead of 3. Added validation before reads, invalidation on known loss and final authority checks before serialization. Targeted replay passed 18/18 with 100% coverage. Recheck connected.mjs in the next full gate.

## 2.3

PG06. Red count was absent instead of 3. G passed 448 with exact nonempty and zero counts. Independent database review reproduced an unauthorized total and visibility restoration. A new red showed 3 instead of absent. Require both comparative and count permission for totals, invalidate on observed scope changes. Targeted replay passed 22/22, 100% and strict checks.

## 2.4

PG07. Initial missing diff now reports one added, changed, no longer visible and unchanged. G passed 452. Architecture review found label reassignment, key reuse and publication before audit failure. Red changed A to B and lost the last acknowledged snapshot. Retain aliases across insertion, tombstone retired identities, discard reusable indexes after permission uncertainty and publish staged records only at release. The two-field fixture reused three cells and rebuilt three. Unchanged refresh reused six. Targeted gate replay passed 27/27 at 100%.

## 2.5

PG08. Held calls completed before the barrier and corrupt worker frames had no UNAVAILABLE result. G passed 459 after adding controlled deadlines, early cancellation, serialization and quarantine. Reviewer reproduced unconfirmed cleanup, late cancellation, delayed release and lossy buffer handling. Corrected final checks and strict string frames, added disconnect abort and explicit synchronous test-reader stop acknowledgment. Invalid UTF-8 embedded in a valid packet now fails. Targeted replay passed 35/35 with 100%. The one-second cleanup reserve leaves 4 s of work for retrieval and 8 s for other operations. The reader is a test double. No database cancellation or process cleanup claim.

## 2.6

PG09. Withdrawal initially had no withdrawn state. G passed 465 after idempotent local invalidation, interrupted publication, terminal denial and disposal. Independent security review reproduced late discovery returning 200 instead of 403, callback exceptions falsely confirming cleanup and retained fixture frames. Added synchronous visibility/authority rechecks, guarded stop and disposal acknowledgments, and captured frames before cancellation. Targeted replay passed 41/41 at 100%. Unconfirmed retirement stays inaccessible.

## 2.7

PG01–10 offline UI. Pair originally focused query instead of pg-add. jsdom covered pairing, preview, citations, controls, refusal, loss and expiry. G passed 474. Chromium keyboard automation initially pressed Enter before Browse became visible at 820. Wait for the actual visible control, then press Enter. An independent first-time operator completed the uncoached keyboard journey and correctly read Orchid. at [7,14). Held work left focus on the document, fixed by focusing Cancel and retaining the withdrawal prompt. A second UX review found lost-ack status, stale discovery labels, timeout and search correction gaps. Two additional failing tests reproduced stale labels and hidden search. Final replay passed 48 workspace cases at 100% and the complete B suite plus strict checks. Six browser combinations cover keyboard and pointer, contrast and reflow at CSS 200% zoom. Preserve the initial errors here. No physical device or assistive technology claim.

## 2.8

PG10. The first phase replay failed on the absent checkPostgres export. After adding the three checkpoints, the actual session returned Cedar while approved. The observer saw before, during and after, with the separate file-only agent grant unchanged. P passed 84 on Windows. G passed 476 on each host with 100% lines, functions and branches. Independent regression review verified both oracle hashes, flagged missing privacy and measurement evidence, and rechecked the new privacy controls. The first privacy check matched static placeholders. Switched to unique dynamic values. A replay then caught navigation racing a close request. Await server onClose within a bounded barrier, then assert disposal and history clearance. B passed twice with this synchronization. See [results](results.md) for the evidence and limits.
