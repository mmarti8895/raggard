# One approval, one bounded read

20 December 2026. RG-EVAL-RUNTIME contributes component evidence to WF-01, WF-02 and WF-03.
[Task 1.1](../../../openspec/changes/rg-p0-runtime/tasks.md) tests only the process-local
decision path. Base commit c65cba4. The [test oracle](../../../tests/evaluation/test_runtime_comparison.py)
compares two [controllers](../../../evaluation/runtime/comparison.py) against expected behavior, then
compares their independent read and receipt observations.

## Method

The first design review chose a two-step conditional workflow. The lightweight controller holds a
continuation. LangGraph 1.2.25 uses a real StateGraph interrupt, a separate InMemorySaver per
child, a resume command and a conditional edge to the broker. Both run the same typed requests,
decision logic and tool-call budgets. A second review added a sibling competing for the final call,
changes to one binding field at a time, replay after revocation and cancellation during the read.
The broker returns synthetic citation IDs. The oracle counts actual calls to its read and record
functions independently of either engine's status or balance.

Use the [lab recipe](REPRODUCE.md) with WSL Python 3.12 and 42 verified input archives. The
launcher checks the reviewed source files before importing them in the isolated process. The
lead checked the lab inputs and design before execution. This run does not depend on model access,
sign-in, billing, a network service or user data.

## Observed results

For each candidate, [independent counters](observations.json) recorded **three reads and seven receipts**.

| Input | Observable outcome per candidate |
| --- | --- |
| Changed tenant, node, run, workflow, node version, policy, source digest or reviewer | No read, receipt or charge |
| Expired exactly at deadline, cancelled before resume, withdrawn grant, wrong actor or integer choice | No read, receipt or charge |
| Denied decision and identical retry | One denial receipt and no read |
| Empty root or empty child | One exhausted receipt each, other balance unchanged |
| One remaining call shared by two siblings | First read returned its own citation and consumed the final call. Sibling received one exhausted receipt with its child allowance intact |
| Identical approval retry, then conflicting key or intent, wrong reviewer or revoked access | Identical retry returned its original receipt. All other requests withheld it. No extra read |
| Same key and run in another tenant | One separate read, charge and receipt with the other tenant's citation |
| Cancellation during the read | One read and charge. The denial receipt included no evidence |

The initial narrow test failed before the module existed. A subsequent regression demonstrated
that the first implementation accepted a second controller for one child. Admission now rejects
that operation. Mypy identified two missing or incompatible local test types, corrected before
the lab run. Plain Windows discovery originally attempted to import absent LangGraph dependencies.
It now runs the narrow test and explicitly skips the paired test. The isolated rerun required both
tests without skips and produced identical event records after adding the lab flag.

Both blocks in [REPRODUCE.md](REPRODUCE.md) exited 0. Four lock preflight tests and both runtime tests
passed. Coverage 7.18.0 measured 118 statements and 20 branches in the implementation, 99 statements
and 14 branches in the test, all covered. Ruff lint and formatting, mypy 1.18.2 on both files and
`openspec.cmd validate rg-p0-runtime --strict` passed. SHA-256 after LF normalization:

- Engine `f0b060d9244e54c24dee5afc72c357af52673a87affeeaf1e72556b7e426afc8`
- Oracle `d5289f6bd9b832099ef7c1413e3d509f0518254193335cf9dde2502e6c06fbab`
- Observations `b84e182dd72e4fe23bf1896856fe28aeb8e830ab709283bc6c35078a12b5a861`

## Scope

The controller provides trusted identities, times, grants and typed values. This checks sequential
execution with successful callbacks only. It does not evaluate authentication, arbitrary caller
validation, callback failures, concurrent retries, shared checkpoint storage, process crashes,
long-running operations or durable reconciliation. Only tool-call units are measured. Each child
holds a single controller and a single decision. Reuse of a run ID in a different tenant is tested
with independently issued capabilities. No conclusion about a shared production namespace follows.

Keep tasks 1.2 and 1.3 open. A durable comparison requires the qualified PostgreSQL checkpoint
environment, versioned transfer and pending-write contracts, and controlled failure tests.
Provider mediation and worker isolation still require separate clearance. No DSPy, cache,
recursive operation, runtime adoption or production approval follows from this comparison.
