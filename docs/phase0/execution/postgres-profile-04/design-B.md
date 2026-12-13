# Design B

A separate candidate entrypoint verifies a pinned alias manifest and passes an immutable VerifiedExecution object to a newly extracted shared runtime. The historical entrypoint and old provenance wrapper remain. Extract roughly350lines of lifecycle/oracles, retaining compatibility exports for historical tests. Candidate selection is explicit and accepts one profile only. Start with -I -B -S and validate lexical environment, resolved interpreter, installed artifacts and startup hooks before adding the verified site path. Repeat the candidate gate for the stalled child, never use the old unverified child route.

Advantages: strong boundary between incompatible manifests and minimal historical CLI change. Risks: broad extraction before delivering the new profile and more isolated import machinery. Rejected global monkeypatching, copied runtimes, arbitrary manifest policy and changing oldpins. Full native/member/python identity and both signal regressions remain required.
