# Proposed sqlite-vec notice disposition

This proposal concerns only the exact sqlite-vec0.1.9 Linux x86_64 wheel with SHA-2561515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786. It is not a distribution approval or a replacement artifact. Task2.3 remains pending.

The wheel has no embedded license/notice files. Its native payload matches the exact upstream release payload, and the tagged Python helper is an exact suffix of its initializer. The generated prefix has not been independently reproduced or assigned a verified licensing scope. The unsigned source commit and release manifest do not supply a signed publisher attestation or complete native component inventory.

## Concrete proposal

Keep the selected wheel unchanged and retain the two byte-exact source texts plus project attribution in [proposed-notices](proposed-notices/ATTRIBUTION.md). Preserve their hashes and source bindings. Do not silently replace the missing-license result with a passing collector result. If the owner later approves a distribution design and the open scope/provenance checks pass, package the applicable supplement alongside every distributed copy and verify recipient access in the actual installed/bundled format. This repository supplement alone does not demonstrate delivery in a future package.

The retained metadata lists MIT and Apache2.0 text names but supplies no SPDX expression or license-file entries. The tagged README supplies no explicit choice. Two license files alone do not establish a blanket MIT OR Apache election for every wheel member. Preserve both while determining their scope; an owner decision cannot substitute for permission from the rights holder.

## Obligations to check against the final scope

| Source text | Required handling if applicable |
|---|---|
| MIT | Preserve the copyright and permission notice in copies or substantial portions; retain the full text in the proposed bundle. |
| Apache2.0 section4(a) | Give recipients a copy of the license. |
| Apache2.0 section4(b) | Prominently identify changed files if modification occurs. No wheel file was changed here. |
| Apache2.0 section4(c) | Preserve relevant copyright, patent, trademark and attribution notices in distributed derivative source. |
| Apache2.0 section4(d) | Carry applicable upstream NOTICE attributions if included by the Work. No NOTICE-named file was found in the complete retained source tree or wheel; that bounded observation does not close unknown nested content. |
| Apache2.0 sections3/6/7–9 | Preserve the full terms, including patent termination, trademark limits, warranty and liability terms; do not imply an endorsement or additional grant. |

The exact source texts, rather than this table, define their terms. The native library's dynamic candidates, possible static/vendored contents and generated prefix require separate attribution/scope closure. No complete product-license compatibility conclusion is made.

## Decision and verification boundary

The approved architecture record expressly excludes assumed distribution-license decisions. The owner must determine whether the intended product is locally evaluated only, operated as a hosted service, or distributed to recipients, and approve the corresponding packaging/license decision when its evidence is complete. This proposal supports that decision without publishing or repackaging anything. MIT/Apache scope and native closure remain evidence prerequisites regardless of distribution strategy.

Fresh verification restored only this163388-byte wheel from the recorded official PyPI URL. Sandbox DNS failed; the approved bounded retry succeeded. The unchanged source/license verifier passed, and all12 existing behavioral verifier tests passed against a temporary copy. It verified exact hashes and release/source relationships without installing, importing or loading sqlite-vec. The original frozen evidence was preserved. [Verification](verification.json) and [archive inspection](archive-inspection.json) record the observed scope.

Independent technical license review and final proposal review are recorded separately. No production/security gate or task2.3 acceptance follows from preparing the bundle.
