# RG-P0-PG-INDEX-14 independent test audit

PR type: mixed (new evaluation Python and review/source documentation).

Disposition: FAIL for regression-test completeness pending two small test fixes. The reviewed implementation's tested acceptance predicates PASS; no current native outcome is claimed. Findings are reproduced test false negatives, not hypothetical native failures.

Scope: accepted Index13 ENTRY-DESIGN public fixture contract, INDEX-CONTRACT-01/02/03; CORE-009/011/012, HUB-024, FR-04/08. Read-only audit of leaf fixture, runtime, synthetic runtime suite, observer as imported by that suite, detached source receipt, and selected adapter source bytes. Original selected adapters were never imported. No native entry, server, prefix builder, preflight, package manager, network, or actual integration test ran. No repository files were edited.

## Findings

1. **P2 — Frozen embedding vectors share their oracle with implementation.** `evaluation/dependencies/postgres_controls/test_index.py:41` constructs expected vector rows from `f.VECTORS`, and line 88 independently checks only alpha. In-memory swapping of beta/gamma in `f.VECTORS` violates the frozen beta=[0,1,0], gamma=[0,0,1] contract but all 24 tests still pass. This also changes the runtime expected-row oracle at `evaluation/dependencies/test_postgres_index.py:58`, allowing the wrong fixed mapping to agree with itself. Minimal fix: define independent literal expected vectors in the test; assert all four embedding inputs, exact three stored vectors, and fresh returned arrays. Do not change the current correct fixture constants.

2. **P2 — Exact traceback origin requirements are not protected by negatives.** `evaluation/dependencies/postgres_controls/test_index.py:73` alters type/message/empty frames only; the public-flow test patches `error_record` with prebuilt success metadata. Removing all file/function/line/migration/index_type checks from the fixture's terminal traceback predicate leaves 24/24 tests passing. Minimal fix: parameterize a wrong value for each terminal-frame field, test an unrelated trailing frame, and add an inert real traceback extraction test for `error_record` without importing the selected adapter. The existing implementation rejects each wrong-field direct probe and correctly extracts an inert setup traceback at line 285 with v=2 and it='flat'; this is a regression protection gap, not an observed provenance bypass in unchanged code.

## Evidence

Commands:

```text
/usr/bin/python3.12 -I -B -S evaluation/dependencies/postgres_controls/test_index.py
/usr/bin/python3.12 -I -B -S /tmp/raggard-pg-index-14/test-audit/audit.py
```

- Original suite: 24 tests, 0 failures, 0 errors.
- Swap-beta/gamma mutant: 24 tests, 0 failures, 0 errors (missed violation).
- Remove-terminal-provenance mutant: 24 tests, 0 failures, 0 errors (missed violation).
- Unchanged predicate direct negatives: wrong file, function, line, migration, index type all rejected.
- Additional unchanged state predicates: wrong dimension, vector type schema, store migrations, opclass schema all rejected.
- Inert generated traceback extraction: terminal frame file `/synthetic/site/langgraph/store/postgres/aio.py`, setup, line 285, migration 2, index type flat; traceback retained and accepted.
- Four configs have distinct outer dictionaries, ANN dictionaries, and fields lists.
- Detached receipt's eight hashes match current bytes. Adapter base.py/aio.py/__init__.py hashes match accepted design exactly.
- `selected_modules_loaded` is empty.

Machine-readable receipt: `results.json`; complete suite logs: `baseline.txt`, `mutant-vectors.txt`, `mutant-provenance.txt`. `audit.py` contains the reproducible inert mutation and direct-probe procedures. Mutations affected only in-memory first-party objects/functions; no tests or repository bytes were weakened.

## Contract observations and limits

Source comparison confirms keyword-only index configuration; async constructor inside a running event loop; public sync setup/put/search and async setup/aput/asearch; dimensions=3, text field, cosine, vector kind; separate direct autocommit dict-row connections; and fresh config per case. Selected async setup omits the synchronous migration condition and raises the exact line-285 ValueError at v=2/it=flat, before migration-2 SQL. The actual [0,1] partial state remains a native observation prerequisite.

Schema/OID queries are schema-bound, vector table dimension/type schema checked, HNSW table OID/schema/AM/ready/valid/cosine extension-owned opclass checked, no flat ANN accepted, stored rows/field vectors exact, alpha full namespace/value/key/finite top score required, no tie for top, async-flat embedding calls/writes rejected, and case loop continues to async-HNSW after the exact finding. Runtime classifications require all four ordered outcomes and the separate extension-creation control. Synthetic lifecycle tests cover cleanup fatality and early startup interruption. Existing-extension branch and no planner/performance claim are explicit.

No current false-positive or false-negative acceptance bug was reproduced in unchanged public validators. SQL execution, adapter invocation, catalog accuracy, actual extension loading, signal execution and namespace regression tests were not executed by this auditor. Runtime boundary security remains the separate security reviewer's ownership; this report does not replace it. Recommended next task: add the two minimal regression protections, regenerate detached test hash receipt, rerun/re-audit, then continue the lead's authorized native phase only after combined review passes.
