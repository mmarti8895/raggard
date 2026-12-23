# Review rg-eval-postgresql-source

## Verify the starting point

Prompt C, 22 December 2026. Base `f28be323a61b50005e941f2bcc07c5a419c79f6a` plus the existing local lifecycle, folder and archive work. Preserve that tree. The [local roadmap](../archive/2026-12-22-rg-eval-section-index/roadmap.md) orders this after folder collection. The original seven active changes include no PostgreSQL source delta. Recheck main specs, any newly synchronized changes and the shared workspace files before D. Serialize overlapping work and return for rebase review on changed requirements or unexplained drift. Leave all existing change states alone.

- The lead and an independent verifier rehashed the [folder candidate manifest](../rg-eval-folder-collection/evidence/inputs.sha256) to `6fdd371f80122e3fbfe8bf55fe50e804a4b20254b486f2d483fb5f2f7c4fd3ad`. All 219 unique sorted relative paths matched raw SHA-256, including 24 PNGs, 17 specific to folders. The original planning aggregate also matched `0d00236db955f95f3639d5a05579fb276bf162a10549f73dbdc28b2c03b6c311` after restoring ten unchecked marks in memory only.
- The [recorded results](../rg-eval-folder-collection/evidence/results.md) report 426 passing unit tests, 100% lines, branches and functions, 20 SDK tests, 75 Windows parity cases and 63 earlier native Linux agent cases. Linux preceded final browser refinements. No fresh full-suite or Linux claim here.
- In this run Node 24.14.0 `node --test nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs` passed 18/18. `.\raggard.cmd workspace --help` returned the existing file modes. In-memory engine exercise used passageRows, keywordCounts by original start, repositoryKeywords and rankRepository with the [fixture](verification.md#reproduce-the-synthetic-oracle). Both Orchid and “Which note mentions Orchid?” matched only A and Violet only B at key 102, start 6. The absent identifier returned no hit. Python 3.10.11 independently reproduced both array digests and the byte slices. No application prototype, database, model or live UI was run.
- OpenSpec 2.4.1 with telemetry disabled reported 30/30 before creation and 31/31 after, with all four artifacts done. All fourteen implementation tasks remain unchecked. C verifies planning quality only. Phase 0 [production readiness](../../../docs/phase0/PRODUCTION_READINESS.md), [remediation](../../../docs/phase0/SECURITY_REMEDIATION.md) and [verification](../../../docs/phase0/VERIFICATION_MATRIX.md) remain independent. [ADR 0013](../../../docs/adr/0013-local-workspace-evaluation.md) grants no new authority.

## Resolve the independent findings

Six native Codex review scopes examined existing evidence and design constraints. Engineering, UX and regression also reviewed the drafted artifacts. The lead owns final integration and validation. No separate gstack suite was available. No implementation or live security certification is implied.

| Review | Issue | Resolution in the proposed baseline |
|---|---|---|
| Architecture | A parallel service, bus or file-shaped registry would duplicate the workspace. | Exclusive paired branch, single source_id, shared ranking and session lifecycle. Keep existing agents unchanged. |
| Database | Direct tables, view-owner privileges and internal DB sessions can violate FR-06 or row isolation. | Only approved projections through separately secured views, forced fixture RLS, effective-role checks and independent tenant controls. |
| Security | A browser session alone lacks current resource decisions and durable admission. | Make live activation conditional on approved authority, audited disclosure and cleanup proof. Test failure before release. |
| Engineering | Rank-based reopening, unchecked worker exit and ambient credentials are unsafe. Preview fingerprinting also reads beyond the visible sample. | Stable field handles, explicit worker scan permission, bounded sample-only replies, no mask-dependent fields, clean exit and current authority before release. |
| UX | Busy state may swallow withdrawal. A lost preview can leave no handle. File labels omit record fields. | Session-wide withdrawal without source ID, explicit uncertainty, permission hints, field-specific actions and byte range examples. |
| Regression | Worker gates could miss Python. A maximum fixture could never exceed the initial aggregate byte cap. | Target worker coverage explicitly. Use a 1 KiB synthetic aggregate cap, direct engine boundary tests and separate native Unix checks. |

## Decide which work to authorize

| Gate | Required decision and owner | Default |
|---|---|---|
| O, offline tasks 1.1–2.8 | Operator approves the exact CLI option, optional paired response, versioned route, workspace OpenAPI, synthetic UI and tests, temporary local loopback and independent disposable controls. | Pending this review. Runtime refuses absent authority. |
| A, live authority | Security and resource owners must identify approved current policy, profile integrity, exact display and processing rights, credential reference resolution and rotation, durable admission, transactional mutation audit, verified query parser and finite budgets. | Blocked. No fabricated authority or secret store. Any new security control, persistent format or dependency needs its own reviewed change. |
| L, live evaluation | Operator and database owner approve exact pinned artifacts, trusted private socket, explicit transport and TLS decision, peer, isolated credential mechanism, role and column grants, reviewed fixture views, RLS, separate seed/change controller, interruption, independent inspection and cleanup. | Blocked. A and L are both required before 3.1. No write permission for the reader. No real data. |
| Outside the change | Public REST, MCP, SDK, direct base reads, production grants, registry persistence, migrations, retained index, new authentication, other destinations, website or other database connectors require separate review. | No expansion. Direct table access would also require revisiting FR-06. |

Prefer the already evaluated driver candidate psycopg 3.3.9 under the [locked evaluation profile](../../../evaluation/dependencies/postgres.lock) and only the PGDG Noble amd64 16.16-1.pgdg24.04+1 server, client and libpq profile described by [ADR 0008](../../../docs/adr/0008-postgresql-local-evaluation.md). Retain [ADR 0009](../../../docs/adr/0009-postgresql-only.md). Reject the historical 16.15 instance. These references do not establish installation, permitted reuse, native library identity, compatibility or current vulnerability disposition. Check signatures, hashes, SBOM, licenses, transitive dependencies, advisories, qualified parser and package contracts before activation. Never bypass a harness pin or silently obtain an alternative. If a new adapter, security policy or dependency is required, return a separate proposal with governance evidence first.

## Rollout and rollback

Introduce the new mode only by explicit selection. Keep legacy file sessions and agent formats unchanged. Start with the test-only injection on synthetic data. After both live gates and independent review, allow one designated local profile for a witnessed trial. If privileges, audit, cleanup, latency or disclosure fail, withdraw locally, stop admission, abort and drain owned processes, verify database closure through the fixture controller and remove only test-owned material. Retain permitted redacted proof. Disable the profile and revert just the opt-in code and docs through review. Never restore withdrawn access or reset unrelated changes. No data migration or production rollout.

## Recheck the seal

Run the following from the root with the existing cached CLI. Do not initialize or install anything.

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$env:DO_NOT_TRACK='1'
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-postgresql-source --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict
~~~

Read [review.sha256](review.sha256) as ten independent raw SHA-256 hashes with two spaces before each path and a final aggregate comment. Exclude only the manifest itself and future evidence/ from planning. Reject links, traversal, missing, repeated or additional files. Sort slash-separated paths relative to this directory by UTF-8 bytes. Feed each UTF-8 path, NUL, ASCII decimal byte length, NUL and exact file bytes into one SHA-256 stream. No line ending conversion. Compare against the separately approved digest. Before implementation require raw bytes. For later recovery reconstruct the original unchecked boxes in tasks.md in memory only and verify implementation changes separately. Retain the immutable review manifest. Never rewrite earlier evidence to match later code.
