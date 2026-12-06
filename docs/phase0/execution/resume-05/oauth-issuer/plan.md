# RG-P0-OAUTH-ISSUER-05

Requirement references remain FR-10, CORE-015, CORE-016 and CORE-017. This task depends on the reviewed diagnostics evaluator and the approved `../oauth-issuer-contract.md`.

The observed receipt contains an unknown-parameter rejection. No real callback, authorization code, state, client identifier or credential is accessed, retained or reused for this change.

## Feature checklist

1. `how` over the affected subsystem. Done. The single-use `_Attempt` parses a bounded callback, validates known unique scalars, binds state and client, then permits one exchange. Listener accounting records typed rejection categories.
2. `architect` for parallel design exploration. Skipped here because the lead compared and approved the scoped contract. Optional exact issuer matching was selected over ignoring unknown fields or requiring issuer presence on previously supported responses.
3. Write the throughput checkpoint as four todo items.
   - Blocking first steps. Verify the reviewed source hash, read the complete contract, then capture behavioral failures.
   - Independent workstreams. Not applicable. The parser correction, fixtures and evidence are one coupled change.
   - Shared mutable state. Each existing pending attempt remains single-use. No shared state is added.
   - Smallest safe decomposition. One delegated worker owns the surgical change. The lead owns fresh independent review and integration.
4. Delegate code-writing to a Codex subagent with a specific scope. Done by the lead. This worker owns only the named evaluator, tests, README and this evidence directory.
5. Verify on the matching surface. Done. All 54 OAuth tests passed in 18.543 seconds. All seven memory-control tests passed in 1.624 seconds. Actual synthetic CLI receipts cover exact and absent issuer fields.
6. Rebase into small, ordered commits. Stack follow-ups. Skipped because this task returns a local patch and does not authorize commits or integration.
7. If the design is contested, `interrogate` before shipping. Not applicable. The approved contract determines the implementation.
8. Run Opening a PR. Skipped because the lead owns review and integration.

The data shape remains a pending attempt with typed rejection categories. The only added scalar is `iss`. If present, its decoded value must equal the pinned issuer exactly. A missing field remains compatible. Duplicate fields and all other unknown fields remain rejected.

Non-goals are new endpoints, new packages, changes to any other guard, production authentication acceptance, live login, provider calls, inference, or billing permission changes. Historical design hashes remain intact. The scoped contract gets its own receipt reference.

Acceptance covers absent and exact issuer success, returning registrations, matched denial, rejection of wrong, empty, duplicate and lookalike issuers, wrong state, replay, expired attempts, zero exchange for rejected inputs, and credential-free diagnostics. The existing OAuth and memory regressions must pass.

Initial source SHA-256 is `fefdfec553fffdcc7431be29679d410de37a6a30dae2db4e93f20c7bc72c72d1`. Contract SHA-256 is `ac2fd72eee4b890093a1c1a315103ca558baf06c1ee864503cbe02282ceab5b0`.
