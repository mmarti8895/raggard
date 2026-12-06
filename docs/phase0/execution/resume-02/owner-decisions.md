# Owner decisions during Phase 0 continuation

Recorded on 2026-12-04 America/New_York. These decisions supplement the existing architecture approval. They do not accept unmeasured dependency, platform, runtime or production gates.

The owner supplied the following instruction in this session:

> We can use this host to benchmark or my gaming pc, chatGPT for LLM provider, any other LLM should be free to use too, spending limit should be configurable via an admin UI, data should be encrypted at-rest and in-transit

## Confirmed direction

- This host is permitted for development benchmarks. Record its actual hardware and resource limits with each result. Its approximately 14.93 GiB of total RAM does not satisfy the PRDs' 32 GiB reference protocol. No reference release target is changed by this record.
- The owner's gaming PC is separate from the development host. The owner delegated the choice of host. The lead selects the current host for local development checks, with actual hardware reported. No gaming-PC access or configuration is needed for this work. Its specifications and approved connection method remain unknown for any later reference run.
- The owner confirmed OpenAI API access. No credential was requested, inspected or copied. Other LLM choices must be free to use unless the owner provides further authorization.
- The owner explicitly set evaluation spending to $0 for now. Paid model and embedding requests remain disabled. Administrators must be able to configure spending limits through the management UI. This extends the existing budget-control and UI requirements, but future UI controls do not override the current zero-spend authorization.
- Product data must be encrypted at rest and in transit. This applies beyond the existing secret-storage requirement. Cipher/key management, backup encryption, local trust boundaries and acceptance tests need a documented contract/ADR before implementation. Synthetic evaluation artifacts contain no real customer data or credentials.

## Traceability and pending implementation specification

Budget UI direction relates to FR-10, CORE-015, CORE-016 and RIH-01. Encryption direction relates to GOV-01, RIH-02, CORE-017, CORE-024 and SECURITY.md. These links identify affected areas; they do not claim that the existing requirement text already specifies every new detail or that any acceptance test has passed.

Before production implementation, record the additional owner requirements in the canonical inventory and a reviewed contract/ADR with explicit acceptance cases. Preserve the approved PRD source snapshots. The existing RG-GATE-IMPLEMENT remains closed.

The owner clarified API access and the $0 evaluation cap through the user-input tool. Current dependency experiments use synthetic in-memory engines and make no provider requests. Real model/embedding quality measurements remain unperformed. A selected no-cost local model would need separate exact artifact, license, hardware and runtime qualification before use. No account access, billing setup or deployment is authorized by inference.
