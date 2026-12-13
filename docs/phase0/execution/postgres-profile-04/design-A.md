# Design A

A frozen profile registry in the shared qualifier selects historical16.15 or PGDG16.16 explicitly, without fallback. Keep the historical manifest and lock pins unchanged. Normalize the two archive record formats only after manifest-digest validation. Use immutable profile/input records, expected versions and extra symlinks. Retain one lifecycle and the thirteen existing oracles. Verify candidate wheel and installed bytes, including typing_extensions.py, before import. A candidate child must receive full profile inputs and repeat provenance, because the old direct stalled-child route bypasses verification. Parameterize signal regressions for both SIGTERM and SIGINT.

Advantages: minimal lifecycle movement, direct execution under isolated Python, common cleanup behavior. Risks: expanding the historical selection surface and sharing incompatible manifest parsers. Rejected copied runners, mutable global overrides, arbitrary manifests and implicit selection.

Add the other design's explicit -S startup and verified site-path activation. Keep historical verify_inputs as an unchanged wrapper rather than generalizing its old pins.
