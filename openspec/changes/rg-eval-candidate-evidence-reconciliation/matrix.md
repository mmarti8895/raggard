# Section-index evidence reconciliation

## Pilot disposition

The ZIP matches the supplied SHA-256. The manifest and summary agree on the target, paths, eight results and pending sign-off. The HTML lists eight unmatched passes. The summary reports one stale record, zero wrong-scope records and no matching result for each check. All four groups remain open. No candidate product check ran during planning. The provenance describes an incomplete workflow search. It cannot establish that no other run exists.

The table follows the pilot's four SECTION-INDEX groups. IDs in the task column belong to the archived change. Every row has the same disposition: historical pass declared, stale for the merge, current result unverified. Replay order starts with D and E. The [replay plan](verification.md) defines commands and proof.

| Group | Check | Task and requirement | What needs fresh evidence | Candidate comparison since closeout |
| --- | --- | --- | --- | --- |
| 2.1–2.2 | D | 2.2 · FR-04/08 | Miss versus denial, damaged index, mid-read revocation, deadlines | Catalog parsing and snapshot validation changed. HTTP and MCP test files stayed identical. |
| 2.3 | E | 2.3 · RIH-04/05 | Cancel, retry, refresh and revoke without stale access or partial writes | Publication cleanup and snapshot handling changed. |
| 1.1–1.2 | A | 1.1 · FR-02, RIH-04 | All passage offsets at 999, 1000 and 1001, heading boundaries | Section helper unchanged. Onboarding and Git reader changed. |
| 1.1–1.2 | B | 1.2 · FR-02, CW-06 | Preview, explicit publication, native launcher caps and refusal | CLI search and its tests changed. Verify checkout bytes. |
| 2.1–2.2 | C | 2.1 · FR-04/08, RIH-05 | Global ranking, blob slices and 128000 offset ceiling | Query, keyword reader and index tests changed. |
| 3.1–3.2 | F-WINDOWS | 3.1 · FR-08, CW-06 | Both Windows launchers, REST, Python, MCP and separately paired Chromium | Parity harness changed. The 61 cases describe the archived observation. |
| 3.1–3.2 | F-LINUX | 3.1 · FR-08, CW-06 | Native Unix launcher and agent transports | Same harness, agent-only mode. No Linux browser claim. |
| 3.1–3.2 | G | 3.2 · all above | Focused and full regression, coverage, lint, browser, governance, independent walkthrough | Test inventory changed. Historical 86/86 and 327/327 are observations. |

## Git comparisons

| Object | Full Git ID |
| --- | --- |
| Pilot merge | `759c11f0767cea9bbc04d202ec25a24908f001e6` |
| Pilot tree | `491ffcedc9105d1870ea6347759e16fd7f31f20a` |
| First parent | `b30aac65f399712aabe3bf302eb36bd3487e45de` |
| Second parent, same tree as merge | `477af42b4b7f7793b18ef25058eb4dfef080c345` |
| Historical closeout | `f28be323a61b50005e941f2bcc07c5a419c79f6a` |
| Closeout tree | `463b8876648aadb025b4ac9c6f01da8df9ac93aa` |
| Planning HEAD, unrelated local edits present | `a04a88bbdff83fa6d4266dcffc75661d30dc4d11` |

Run these local commands without a path restriction. Count each rename once. The pilot used a selection from a 300-file response.

~~~text
git diff --name-status -M 759c11f0^1 759c11f0
git diff --name-status -M f28be323 759c11f0
~~~

| Base to pilot | Added | Modified | Renamed | Deleted | Total | Pilot paths affected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First parent | 298 | 47 | 42 | 0 | 387 | 12 of 12 |
| Closeout | 163 | 33 | 17 | 0 | 213 | 8 of 12 |

Under `nexus/`, the eight are `README.md`, `agents/keywords.mjs`, `agents/onboarding.mjs`, `agents/query.mjs`, `cli-search.mjs`, `tests/cli-search.test.mjs`, `tests/index.test.mjs` and `tests/parity.mjs`. The other four are `agents/sections.mjs`, `tests/onboard.test.mjs`, `tests/query.test.mjs` and `tests/sections.test.mjs`. The changed `agents/git.mjs` lies outside the twelve. Include dependencies even when their labels or bytes stayed unchanged.

## Compare the raw manifests

Read Git blobs with `git cat-file --batch` using each revision and repository-relative path. Compare SHA-256 over the returned payload only. For the archived manifest, 16 literal paths retain the old directory. Compare them separately by replacing only the leading `openspec/changes/rg-eval-section-index/` with `openspec/changes/archive/2026-12-22-rg-eval-section-index/` in memory. Keep both paths and the original digest. Do not update a manifest.

| Record and revision | Manifest SHA-256 | Exact blob matches | Interpretation |
| --- | --- | ---: | --- |
| Section index at closeout | `03253ec7c49adb1f47e83d3a74c6cedd0606ce9f9048710d4bf428f4b9fbc1a3` | 39/40 | The historical report records 40 raw working files. The Git blob for the Windows launcher differs. |
| Archived section index at merge | `dda6fa86f59d5890b695ec1bb47e94c8c55577bc837c1a006cbe49670a5647f6` | 30/40 after relocation | Eight pilot paths, Git reader and launcher differ. |
| Catalog lifecycle at merge | `153c4b0389265617f9ab915fc802d9444400122cbce3cb5349e5c8de6a42c917` | 159/181 | Reports 385 Node passes, 66 Windows comparisons and 63 Linux agent cases. Includes Finalmarker and withdrawal. Parity bytes differ. |
| Folder collection at merge | `6fdd371f80122e3fbfe8bf55fe50e804a4b20254b486f2d483fb5f2f7c4fd3ad` | 200/219 | Reports 426 Node passes, 75 Windows comparisons and 63 Linux agent cases. Linux preceded final edits. Parity bytes differ. |

The local `raggard.cmd` has one CRLF among ten line endings. Its SHA-256 `57543ed850342bb4392675c5079eeb0a0558555509a407de122f70451830f09d` matches the historical raw entry. Replacing CRLF with LF in memory reproduces the Git bytes. The candidate declares `text eol=crlf`. Record fresh platform bytes separately. Neither normalization nor a local match authenticates the historical checkout.

## Source locators

At the pilot merge read `tasks.md`, `verification.md`, `specs/nexus-incremental-indexing/spec.md` and `evidence/{results.md,inputs.sha256}` under `openspec/changes/archive/2026-12-22-rg-eval-section-index/`. Read both evidence files under each of `openspec/changes/rg-eval-catalog-lifecycle/` and `openspec/changes/rg-eval-folder-collection/` at the same merge. Their later archive locations in the planning checkout are different.

| Pilot input | SHA-256 |
| --- | --- |
| Raggard-PatchProof-pilot.zip | `045cb6f3b27fbf8a0013820dfde1716964bcbf25a0622b65cc05c5907a179526` |
| raggard-pilot-manifest.json | `31bd9f60fa76ebfa5514a903a0e93ef30e48b8da7eaaa4f888dd82bbee8feb5c` |
| Raggard-PatchProof-summary.json | `3c92920d1d3f9b393a8e8a00bf643c1f59b7b4cf4d2c8cc63d61737bf3fc021d` |
| Raggard-PatchProof-report.html | `10dbcbdcc5819511290c6480977123b1e1aca08a4bd431b38a9ea174a5686917` |
| Raggard-pilot-provenance.md | `e51162400d9e70d0a1edc17ff5191d9fa0bea6ac938c8be8827424336a96eb2b` |
