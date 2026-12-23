# Local-first delivery plan

**Start on the developer machine.** The first demo is a person and an agent client finding the same final passage in a long guide and opening the exact source line. Use the existing CLI, Nexus workspace and query adapters. Use synthetic HTTP credentials and independent browser pairing. No model, real credentials, Hyper-V, Windows Sandbox or WSL administration is needed for this demo. The remaining Hermes work stays parked.

This plan applies [local engineering track A](../../../docs/adr/0014-phase-zero-tracks.md) and the [existing prerequisite rules](../../specs/p0-tracks/spec.md). The three levels describe evidence for a claim. They do not replace the A/B/C tracks or impose three sequential gates on every change.

## Which verification applies?

| Level | Where and when | Required evidence | Claim permitted |
| --- | --- | --- | --- |
| 1 · Local application and services | Default for every ordinary change. Use existing tools, a temporary private directory, synthetic files and short-lived test processes on the local machine. Bind only existing approved local services to loopback. | Red/green tests, full relevant coverage, real interface and accessible browser checks, refusal, cancellation, cleanup, independent review. Keep platform-specific results separate. | Only the local behavior actually exercised. |
| 2 · Functional AI integration | Only for model or agent behavior. Require scoped consent, a disposable profile, verified containment, explicit model and destination, limits, no fallback, synthetic grants and verifiable cleanup. | Match genuine tool events and returned evidence to the same source pin. Check misses, withdrawal, interruption and recovery. | Only the tested client, model, host and scope. |
| 3 · Security qualification | Separately scheduled for hostile inputs, privilege boundaries, tenant separation and release claims. Use an approved isolated environment with the controls needed by that test. | Independent denial, isolation, lifecycle and recovery evidence plus applicable dependency and security reviews. | Findings go to the existing acceptance owners. No automatic release. |

Every level retains authorization, privacy, resource limits, negative tests and dependency governance. If a specific activity needs stronger controls, defer that activity. Continue independent local tasks. Never run an uncontained agent on an ordinary profile. Level 1 permits ordinary synthetic tests without a sandbox and cannot certify live Hermes.

[Hermes 3.2 and 3.3](../rg-eval-hermes-stdio/tasks.md) stay unchecked. No more W1 diagnostics, VM provisioning or design work is scheduled here. Changing that approved plan requires its own review. Preserve held platform, dependency and runtime decisions and the [production gates](../../../docs/phase0/PRODUCTION_READINESS.md).

## Product sequence

Only row 1 is proposed for implementation in this change. The others are planning notes. Use one reviewed change per independent behavior after checking what already works.

| Order | User outcome | Reuse and dependency | Demonstration that earns acceptance |
| --- | --- | --- | --- |
| 1 · [Long documents](proposal.md) | Find an answer after passage 1,000 through the same service used by people and agents. | [Completed evidence journey](../archive/2026-12-21-rg-eval-evidence-journey/verification.md), existing sectioner and keyword index. | Search the last line via CLI, REST, Python, MCP and an independently authorized workspace. Compare the original bytes. |
| 2 · Source lifecycle | See what is connected, preview changes, refresh and withdraw without editing JSON. | Card 03 in the [roadmap](../archive/2026-12-21-rg-eval-evidence-journey/roadmap.md). Short-source work can start independently. Long-source acceptance uses row 1. | Compare a pinned version with a changed checkout, withdraw access during a read, retry a failed refresh and show no stale results. |
| 3 · Folder as one source | Choose a folder and review nested files under one named source. | First exercise [existing folder connection](../../../README.md#search-a-folder-or-a-whole-git-checkout) and [source refresh](../../specs/nexus-cw-sources/spec.md). Add only the missing picker or collection UX. Use row 2 for lifecycle actions. | Preview relative paths, duplicate basenames, skipped files and totals. Confirm once, search by source, open a child citation, refresh or remove the collection. |
| 4 · PostgreSQL as a source | Select an authorized view and permitted columns, preview, then query attributable rows. | [RIH-01 and SCN-06](../../../docs/requirements/resource-integration/PRD.md). Existing database storage is separate from a source connector. Start with synthetic rows. | Deny writes, arbitrary SQL and excluded columns. Show a stable authorized row reference, snapshot time, refresh and immediate revocation. |
| 5 · Website as a source | Preview a reviewed set of pages, search a captured revision and open a cited location. | Start with saved synthetic pages. P0 covers allowlisted read-only HTTP/OpenAPI. Require separate scope review for HTML acquisition, external access or crawling. | Preserve canonical origin, capture time, content digest and text offsets. Reject unexpected destinations, private network targets, unsafe redirects and active content. Bound size, depth and time. |

Use the existing source registration and ingestion contracts wherever applicable. A browser folder selection grants access only to the selected file bytes. Never infer host paths, future disk access, automatic sync or an agent grant. Re-selection is required for a browser-only update. Keep file, database and web inputs untrusted. Provide keyboard-accessible preview, clear exclusions, confirmation, progress, retry and withdrawal. Keep management operations operator-only. Authorize each agent read independently.

**First milestone for review.** A new user can connect a synthetic source, find the right passage, inspect it, withdraw access and observe a safe refusal without a model. Record gaps at the affected interface. Production adoption, distribution and publication remain separate decisions.
