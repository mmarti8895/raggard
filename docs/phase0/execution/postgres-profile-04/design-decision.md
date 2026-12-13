# Candidate runner design decision

Use design A, the frozen profile registry with a shared lifecycle. The independent blind reviewer scored both designs23/25 and chose A to avoid extracting roughly350lines before proving candidate behavior. Preserve the existing historical verify_inputs function and its digest pins. Dispatch candidate provenance separately.

Graft design B's enforced -I -B -S startup, lexical environment binding, exact environment-snapshot verification and verified site-path activation. Candidate children must repeat the same gate before imports. No mutable-global monkeypatch, copied lifecycle, arbitrary manifests or fallback.

Use a frozen profile/input record to carry expected versions, manifest identity and child command selection. The manifest can describe bytes and paths but cannot redefine expected case outcomes. CLI selection is explicit. Main and direct child routes both fail closed. Existing historical CLI calls must be updated to name their profile.

Lead owns manifest/contract/alias/evidence. One worker owns runner and tests while lead is read-only. Independent code review follows before live qualification. Namespace and full adoption remain separate.
