# OAuth evaluation continuation

Task `RG-P0-OAUTH-04` continues the reviewed RG-P0-OAUTH-03 design. Parent tasks remain RG-P0-DEPS and RG-P0-RUNTIME. Requirement references are FR-10, CORE-015, CORE-016 and CORE-017. The owner enabled full session access and instructed the lead to continue. Paid evaluation remains $0. No push, merge, deployment or publication is authorized.

## Feature steps

1. `how` over the affected subsystem. The prior design and independent review define the evaluation boundary; no production provider exists.
2. `architect` for parallel design exploration. Reuse the two retained candidates and fresh independent comparison from oauth-03.
3. Write the throughput checkpoint as four todo items.
4. Delegate code-writing to a Codex subagent with a specific scope.
5. Verify on the matching surface.
6. Rebase into small, ordered commits. Stack follow-ups. Skip commits/rebase because this is a shared dirty checkout and no landing was requested.
7. If the design is contested, `interrogate` before shipping. No contested design at continuation start.
8. Run **Opening a PR**. Skip remote publication because it is not authorized.

## Throughput checkpoint

- Blocking first steps. Recheck host tools and public endpoints after permission change. Verify credential-memory controls before any real authorization.
- Independent workstreams. One worker owns the evaluator and synthetic protocol tests. Another owns the Linux memory guard and real child-process tests. The lead owns repository integration and live execution. A fresh reviewer inspects the assembled result.
- Shared mutable state. Workers write separate temporary directories. Only the lead changes the repository. No credential, OAuth callback, token-bearing response or authorization URL enters persisted evidence. At most four agents run concurrently, including the lead.
- Smallest safe decomposition. One registration, one fixed prompt, one returned model, zero retries, no tools, no refresh daemon and no API-key route. Live inference requires confirmed subscription-only billing. The first prepared handoff can authorize and discover models without inference.

## Data and scope

The selected data shapes are a stable nonsecret registration, a single-use pending OAuth attempt, an in-memory verified session and an allowlisted result receipt. Separate protocol state from raw untrusted responses. The public operation is one bounded `run_smoke` invocation. Tokens never leave the protected credential process.

The system browser and in-app browser remain unavailable through CUA. The Chrome DevTools tool reports a missing Google Chrome executable. Use an official sign-in link in a manual same-host browser handoff after implementation and review. Full access does not itself supply a browser connection.

## Acceptance and verification

Implement the conditions in `../oauth-03/independent-design-review.md`. Observe failing behavioral tests before repairs, then successful positive and denied-path controls. Verify actual Linux locking and non-dumpable state in child processes. Drive the CLI and a synthetic loopback callback, review independently, resolve defects, and run regression tests. Record exact commands, outputs, exit codes and artifact hashes.

Live authorization requires fresh user login and consent through OpenAI. Plan grants, exact model availability and any provider usage remain unverified until observed. The owner deferred the provider `max_output_tokens` test only. Production isolation, budget and dependency gates remain closed. No real project or customer content is sent.

If the owner must complete the browser handoff, preserve a reviewed runnable evaluator and exact resumption instructions. Never request pasted codes, passwords or tokens. Never present synthetic tests as live-provider success.
