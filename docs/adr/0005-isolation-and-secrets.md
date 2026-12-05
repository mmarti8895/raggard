# ADR 0005. Worker isolation and credential boundaries

Status: proposed. Sources: FR-06/11, RIH-02/03, SCN-03 and both security sections.

Connectors are trusted, operator-installed, signed/pinned code executed with dedicated identities, explicit endpoints, bounded output and resource limits. Declarative nodes never install code. Connector workers resolve only their credential reference. Models and recursive sandboxes receive neither secrets nor unscoped clients.

Recursive execution starts disabled. A DSPy interpreter is not a security boundary. Evaluate WASM or microVM isolation for shared tenancy, including broker-only communication and no ambient host filesystem, shell or network. Non-root processes, dropped capabilities and containers alone are not claimed sufficient for arbitrary hostile code. Keep recursion disabled until the chosen boundary passes breakout and inherited-budget tests.

Use encrypted local secret storage with an external key and rotation. Evaluate a maintained cryptographic implementation rather than custom cryptography. Vault/KMS remain optional adapters. Provider calls go through a policy-aware gateway; residency/classification restrictions apply to fallback and retries.

Verification covers SSRF/rebinding/redirect/IPv6, symlinks, archives, parser resource exhaustion, plugin signatures, OAuth expiry/rotation, provider audience checks, credential redaction and sandbox escape. Exact library and sandbox selections remain dependency gates.
