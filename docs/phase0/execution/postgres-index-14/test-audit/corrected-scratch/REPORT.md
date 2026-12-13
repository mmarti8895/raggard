# RG-P0-PG-INDEX-14 corrected test audit

PR type: mixed.

**Scoped PASS. Both initial P2 test gaps are resolved in reviewed scratch tests.**

Reviewed test file: `/tmp/raggard-pg-index-14/runtime/test_index.py`, SHA256 `1b277bea375252b8c2904a0f7cec73572afb9dce745e582b51a90dd108096067`. This audit loads the unchanged integrated runtime, observer and leaf fixture. It is contingent on lead integration preserving the reviewed test semantics and refreshing the detached test source receipt; repository still contains initial test bytes at this observation.

Independent command:

```text
/usr/bin/python3.12 -I -B -S /tmp/raggard-pg-index-14/test-audit/corrected-scratch/audit.py
```

Actual results:

| Check | Result |
| --- | --- |
| Unchanged implementation, corrected suite | 27 tests; zero failures/errors |
| Swap beta/gamma contract vectors in memory | Detected: 2 failures, 2 errors |
| Remove five terminal provenance checks in memory | Detected: 6 failures, zero errors |
| Direct wrong file/function/line/migration/index-type probes | All rejected |
| Wrong dimension/type schema/store migrations/opclass schema | All rejected |
| Generated inert traceback extraction | Exact terminal frame/locals extracted; retained traceback; accepted |
| Distinct config/ANN/fields objects per case | Confirmed |
| Integrated eight-source receipt and three selected adapter byte hashes | Match original reviewed values |
| Selected dependency imports | None |

The stored-vector oracle now consists of independent literals. All four embedding inputs have independently stated expected float vectors. Each provenance field has a negative case, the terminal rather than an earlier traceback frame must match, and a generated inert setup function checks actual traceback extraction. Existing tests remain present; no implementation or acceptance controls were relaxed.

Detailed results and logs: `results.json`, `source.json`, `baseline.txt`, `mutant-vectors.txt`, `mutant-provenance.txt`. Original failed audit remains separately frozen in `../initial/`. In-memory mutations are discarded; repository bytes were never modified by this auditor.

Acceptance scope remains INDEX-CONTRACT-01/02/03 test review and static selected-source compatibility. No selected source was executed, no PostgreSQL/prefix/preflight/native operation occurred, and no actual four-case, signal, performance, isolation, or security success is claimed. The separate security review and lead integration/native-evidence prerequisites remain applicable.
