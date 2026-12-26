# Verification

O, Q and V refer to this proposal only. The parent [verification matrix](../rg-eval-postgresql-source/verification.md) retains U, B, P, G, W and L. Run only authorized groups. Proposed targets below do not yet exist. Never count a missing target or a mock as live evidence.

## Acceptance by task

Start with the failing assertion, capture its actual reason, make the smallest fix, replay green, then inspect the named boundary and repeat after independent review. Record any control that fails to detect the intended defect.

| Task | First red case and required proof | Owner and surface |
|---|---|---|
| 1.1 | A valid alias and matching digest paired with another tenant's launch. Reject before dispatch. Cover a worker replaced between secret admission and delivery, duplicate aliases, wrong issuer, substituted pins, stale time, revoked grants, swapped channel, reused approval and incompatible profile. | Security, private policy API |
| 1.2 | Revoke between admission and send. Hold every wait independently, including after a receipt commits and before transfer. Exercise lost commit, audit failure, operation replay, wrong audience, compare conflict, changed epoch, cancel, expiry, fourth distinct sample and unauthorized total. Require zero release and bounded denial counts. | Architecture and engineering, injected ports and virtual time |
| 1.3 | An extra token on a valid projection passes a naive prefix check. Mutate whitespace, comments, bytes, casts, functions, CTE, lock, semicolon, metadata ID, order, duplicate column, parameter type and limit. Accept only the canonical reviewed trees. | Database and security, parser and independent vectors |
| 1.4 | A staged profile alone suggests live readiness. Check every unresolved gate stays blocked. Confirm the normal CLI still rejects the alias before pairing and no new agent capability appears. | Regression and UX, existing launcher and contracts |
| 2.1 | Mismatched loader, interpreter, root ownership, unexpected member, changed digest, missing finite limit or unapproved run. Zero cluster launches. Verify empty cleanup and recheck before each run. | Security and regression, actual preflight |
| 2.2 | Missing audit, failed rotation, substituted server, trust authentication, wrong peer or role, inherited privilege, unmapped login and bypass-capable owner each fail independently. Compare key 102 across both principals against controller bytes. Inspect effective ACLs without destructive SQL. | Database and security, independent session and control records |
| 2.3 | Force lock waits, cancellation and revocation during active SQL and before each authorized send. Prove deadline, rollback, worker exit, independent backend and lock absence. Lose observer confirmation, interrupt controller and restart. Quarantine uncertain state. Verify successful manual retry only on fresh authority. | Engineering and architecture, instrumented fixture |
| 2.4 | Expired proof or changed file cannot open the launcher. Replay representative, maximum and over-limit cases. Require no disclosure, orphan, external route, unrecorded grant or budget extension. Reconcile all findings. | All reviewers, sealed lab report |

## O. Offline verification

Use existing tools from the repository root. Test pure policies, fixed byte vectors and in-memory doubles only. No profile activation, connections, runtime staging or implicit tool installation. Include new files as introduced. From 2.1 include tests/postgres_authority_lab.py in lint, typing and coverage and require all three test modules after Q1 approval.

~~~powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$targets = @('nexus/postgres_authority.py')
$tests = @('nexus/tests/test_postgres_authority.py')
# From amended 2.1 include the lab and supervisor pairs. Set the approved task.
$task = '1.1'
if ($task.StartsWith('2.')) {
  $targets += 'nexus/tests/postgres_authority_lab.py'
  $tests += 'nexus/tests/test_postgres_authority_lab.py'
  $targets += 'nexus/tests/postgres_authority_supervisor.py'
  $tests += 'nexus/tests/test_postgres_authority_supervisor.py'
}
$includes = ($targets | ForEach-Object { "*/$_" }) -join ','
& $py -B -m unittest discover -s nexus/tests -p 'test_postgres_authority*.py'
& $py -B -m coverage run --branch "--include=$includes" -m unittest discover -s nexus/tests -p 'test_postgres_authority*.py'
& $py -B -m coverage report -m --fail-under=100
& $py -m ruff check @targets @tests
& $py -m ruff format --check @targets @tests
& $py -m mypy @targets @tests
node --test --test-name-pattern="exclusive PostgreSQL" nexus/tests/cli-workspace.test.mjs
node --test nexus/tests/engine.test.mjs nexus/tests/policy.test.mjs nexus/tests/workspace.test.mjs
& $py -B -m unittest evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.postgres_controls.test_portability_profile
& $py -I -S -B -m unittest discover -s evaluation/dependencies/cache_exclusion
~~~

Run commands individually and stop on nonzero exit. Set the task before evaluating the target list. Require every named module in the report, including the lab entry point from 2.1. Use an isolated COVERAGE_FILE and temporary caches. Verify the actual imported module path and a nonempty report. Require 100% lines, branches and functions for every changed module including harness code. Check each function and error path explicitly. Include SQL allow and deny behavior in Q. Never remove coverage targets or suppress findings. Preserve existing Nexus thresholds. Run V on every task.

### Native qualification amendment

| ID and stage | Red case before change | Required green evidence |
|---|---|---|
| PA01/07, 2.1 O V then Q | Legacy five-process permit, missing cap, reordered or repeated role even with equal caps, missing or forged final resource readings, forged session, lost witness, missing initial cap | Exactly four distinct role-bound caps and samples. Keep all five byte-charge categories. Retain independent high-water charges and verified final CPU and RSS after exit. Unknown final use blocks acceptance. Replace relay and Job checks with actual local custody, session and hard-limit evidence. Require independent normal exit and durable receipt reconciliation. Direct unbound entry still exits 4 silently. |
| PA04/07, 2.2 O Q | Two readers across tenants, fifth SQL login, slot reused while closing | Reject before connect. Witness peaks at each boundary. No role can borrow a slot. |
| PA06/07, 2.3 O Q | Held statement, wrong backend start, second cancellation, observer loss | Verify real user cancellation separately from timeout, backend termination or PID reuse. Show rollback, lock release, worker exit, no extra login, independent final zero and quarantine on any doubt. |

Use inherited enforced limits from first instruction. Measure each role independently including bootstrap and disposal. Linux RLIMIT_RSS alone is insufficient. Do not assert availability without measured proof. Preserve existing time and byte ceilings. Run O with both supervisor files and existing 100% gates. A synthetic success cannot grant Q.

### Q1 controls for Task 2.1

| Requirement | Red then green under O with controlled clocks and synthetic ports | Evidence required under separate Q authority |
|---|---|---|
| PA01 | Wrong token, shared identity, replayed or relayed proof, changed issuer or revision, substituted bootstrap, launch proof leak to descendants, loss of either owner, concurrent attempts, crash before and after each durable transition, rollback and restart. | A current confirmed launch and authenticated channel, independent pins and effective rights, rejected unauthorized invocation and consumed permit across restart. |
| PA04 | Changed or oversized input, link or mount swap, writable ancestor, extra member, missing worker comparison, stale signer receipt, loader injection, missing security disposition or unexpected map. Apply the existing cache exclusion check_source directly to the new entry point too. | Independently measured relocated projection, exact bytes, membership and loaded closure. Zero candidate execution, sockets and cluster starts. |
| PA07 | Below, at and above each cap. Stage denial, blocked worker, observer loss, stale snapshot after cleanup, forged zero, surviving descriptor, failed sync and lost acknowledgment after guardian exit. Prove durable exclusion and fresh observation. | Measure ordinary and interrupted runs separately. Witness a held inspection before controlled interruption. Confirm fencing, process exits, exact disposal and post-restart quarantine on uncertainty. No sleeps or automatic retry. |

Require distinct one-use grants for distinct admitted attempts. Use synthetic faults for destructive crash cases. No real interruption without exact process and cleanup authorization. Missing enforcement or proof keeps 2.1 open. Run O and V after independent review and record coverage by module and named function including both platform paths.

## Q. Separately approved qualification

First repeat the [artifact checks](dependencies.md). Proposed dedicated harness commands follow. Each invocation requires an authenticated private runner channel and an exact unexpired run approval. Ordinary invocation must refuse before opening anything. Restrict preflight to read-only checks after authorized staging. Each subsequent mode creates only the approved disposable fixture and tears it down even on failure.

Example argv for the **approved supervisor only** follows. Here LAB is the independently pinned absolute root, never an inherited variable. The supervisor supplies a clean allowlist environment before exec. Verify that root and the import set before enabling explicit imports under isolated Python. Do not run as standalone shell commands.

~~~text
/usr/bin/python3.12 -I -S -B LAB/nexus/tests/postgres_authority_supervisor.py preflight
/usr/bin/python3.12 -I -S -B LAB/nexus/tests/postgres_authority_lab.py fixture
/usr/bin/python3.12 -I -S -B LAB/nexus/tests/postgres_authority_lab.py observations
~~~

Only the protected Q1 supervisor may call lab.preflight through the verified private import. Require direct lab exit 4 with empty output in all three modes and refusal by the new entry point without its trusted channel. Fixture and observations remain future targets. Apply the remaining live checks only to their separately authorized tasks. A separate missing-channel test must refuse each mode without a connection. Never credit this as supervised success. Require actual preflight receipts, observed starts and stops for the live modes, and independent positive data and negative controls. Test connections, data reads and audit effects independently. Repeat the [source oracle](../rg-eval-postgresql-source/verification.md#reproduce-the-synthetic-oracle) and both allowed projections, zero, denial, overflow sentinel and cross-tenant cases. Include an outage of the control database, old credential denial after rotation, swapped login, PUBLIC and template privilege checks, and process death with an unacknowledged transaction. Use control transactions and observable lock barriers, never sleeps. Prove the observer recognizes a held operation before interruption. Compare server Parse/Describe, translated bytes, actual backend identity, schema, settings, effective grants and loaded libraries with the independent profile. Bound metadata, sample, response and worker bytes before allocating. Test below, at and above each independently enforced cap, cumulative operation IDs and samples across workers, and changed nonwinning rows before release. Count source, worker, control, cancellation and observer resources separately. Measure peak RSS, CPU, I/O, time by phase, maximum policy age, worker and connection counts for ordinary and maximum cases. The lab envelope itself requires preapproved finite bounds. Keep the final profile blocked without representative measurements and owner approval.

Repeat the existing source G, U and P groups under separately approved loopback, synthetic file grants and compatible runtimes. Ordinary launcher refusal must remain intact. Source W, L and live B require the subsequent approved source change. Its reviewers must repeat actual operator and transport checks. Qualification here cannot substitute for them.

## V. Integrity and evidence

~~~powershell
$env:OPENSPEC_TELEMETRY='0'
$env:DO_NOT_TRACK='1'
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate rg-eval-postgresql-authority --strict
npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec validate --all --strict
git diff --check
git status -sb
~~~

Record actual revision, exact planning and changed-file hashes, tool identities, expired or withheld approvals, command exits, assertions, elapsed and resource limits, cleanup, redacted receipts, reviewer findings and corrections under evidence/. Omit raw credentials, profiles, paths, statements, identifiers and record text from diagnostics. Use approved synthetic labels for UI captures only. Recheck approvals, input manifests and dependencies before resumption. Preserve failed attempts and the earlier source seals.
