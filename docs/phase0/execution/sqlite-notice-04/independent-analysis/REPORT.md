# SQLite-vec notice recommendation — independent technical review

**Disposition: proposal ready for owner review; OpenSpec 2.3 remains incomplete.** The architecture approval explicitly excludes assumed distribution-license decisions. No legal approval, package adoption, or complete native-license closure is claimed.

## Exact evidence

The wheel SHA-256 is `1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786` (163,388 bytes). This review read the separately reacquired wheel under the verification agent's temporary directory and verified its bytes against the retained identity; the original historical repository wheel path is absent. Its six members contain no license or NOTICE file. `METADATA` declares “MIT License, Apache License, Version 2.0” but no `License-Expression` or `License-File`.

Five retained source files pass SHA-256, byte-length and Git-blob checks against the exact nontruncated tree `4158801ed18d6b5f36b82661d391b1ce92208ccb`, linked by existing evidence to commit `e9f598abfa0c06b328d8fe5da9c3760cce74be10`. The README links the Python package but supplies no license-election statement. Two license files and comma-separated metadata do not independently establish an `MIT OR Apache-2.0` or `MIT AND Apache-2.0` expression or component-wide coverage. Preserve both texts until that scope/choice is reviewed.

Release-manifest wheel size/hash match. The wheel's native payload equals the exact retained release archive payload (`5923730861b86c707cca5602b5f91092f9e52a46706dbc6e269fd4bb9c4498e8`). The 1,404-byte tagged helper is an exact initializer suffix. The remaining 501-byte generated prefix has no independently established source/build correspondence in this evidence. The workflow describes generation but does not reproduce it; build-tool version is `TODO`. None of these byte comparisons is a signed publisher attestation or reproducible-build claim.

## Proposed deliverable

The draft `proposed-notice-bundle/` contains the unchanged complete MIT and Apache source texts, a clearly labeled Raggard supplemental attribution index, and component provenance. It does not alter/repack the original wheel or impersonate an upstream NOTICE. Proposed delivered locations are `licenses/sqlite-vec-0.1.9/LICENSE-MIT`, `LICENSE-APACHE`, `THIRD_PARTY_NOTICES.sqlite-vec.txt`, and `component-provenance.json` in each applicable final distribution. The owner must choose the actual product/image/installer locations and approve compatibility/scope. A repository evidence directory or web link alone is not the proposed recipient delivery mechanism. Packaging verification must inspect the actual release/install output.

The MIT text requires its copyright and permission notice with copies or substantial portions; the draft preserves its complete disclaimer as well. If Apache terms apply, section 4 requires supplying the license, prominent change notices in modified files, applicable notices in distributed source derivatives, and retention of applicable upstream NOTICE attributions when supplied. No NOTICE or COPYING path is observed in this nontruncated source tree or six-member wheel. This is a bounded absence observation, not clearance of generated or native components. Keep the full Apache patent, trademark, disclaimer and liability text. Do not imply endorsement.

## Remaining distinctions and next actions

The read-only native inventory observes `DT_NEEDED: libc.so.6`; three loader candidates are ambiguous, runtime linkage is unobserved, and static/vendored closure remains unresolved. “Pure C/no dependencies” in the README is not a complete compiled-component or host-runtime license inventory. Determine which runtime/native bits the eventual image or installer distributes and qualify their exact notices separately under task 2.4. Do not infer that dynamically referenced libraries are embedded in this wheel.

Before closing 2.3: resolve generated wrapper provenance/license coverage; record the owner's license-expression/scope, distribution mode and product-license decision; independently review the notice bundle and selected native obligations; verify final recipient delivery. Preserve the artifact collector's missing-embedded-notice finding and record any approved supplemental-bundle disposition separately. Supplying both source texts alone does not settle those points.

All checks used standard-library file, archive, JSON and digest reads. Candidate code was never imported or loaded. No network requests, repository edits, installs, approval changes or task checkbox updates occurred. Outputs are confined to `/tmp/raggard-sqlite-notice-04/analysis/`.
