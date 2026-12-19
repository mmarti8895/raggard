# Selected async-flat public path assessment

Read-only source/receipt assessment. No selected-package imports, database connections, native execution, network calls, or repository modifications were performed. Runtime behavior of the proposed additional case remains UNVERIFIED.

## Selection and byte identity

Repository: `/home/mars/Desktop/projects/raggard`.
Manifest: `eval/manifests/postgresql-namespace-candidate.json` selects the 38-wheel, 1992-member namespace snapshot through:

- `docs/phase0/execution/postgres-namespace-11/closure.json`, SHA256 `7bb80a027cf295c383a8eef687a9edf622a45683f13a8851a8fe3ef7ddc6abc7`.
- `docs/phase0/execution/postgres-namespace-11/installed-snapshot.json`, SHA256 `a27f362c48b1cca3ce14130ddbe5271570e0417972f863b45567b116887987e2`.
- `/tmp/raggard-pg-namespace-04/wheels/langgraph_checkpoint_postgres-3.1.3-py3-none-any.whl`, SHA256 `050ae583223e24d97747f27b9e06e7345bf13c972f1fb6ed33bb3d1f9c11cee4`, independently recomputed.

Site root: `/tmp/raggard-pg-namespace-04/venv/lib/python3.12/site-packages`.
Files below matched snapshot hashes. The first three were additionally compared byte-for-byte with the selected wheel:

| Relative source | SHA256 |
|---|---|
| `langgraph/store/postgres/base.py` | `d17a3fd90e9d74930ddc1b4ee5ce8f30c20d1d972bf446d3412009c83798abf3` |
| `langgraph/store/postgres/aio.py` | `a0362f730898e615f6101537c6be0fefc6dcea2a45883ac9717a89e5daf8e57c` |
| `langgraph/store/postgres/__init__.py` | `1c3df4c5c3dfe1b6b5296a2f5fa7b93527aea1181e52bd043b523f27847a96fe` |
| `langgraph/store/base/__init__.py` | `b44aef2b8aa293fdf6c9dac2bc003ab6108da7127e4a45e3611cb619997b1b8c` |
| `langgraph/store/base/batch.py` | `88a1453211738f4499f7cd1aceeb26ac92d7fac6b81783889bf6e6b703940709` |

## Observed defect

`postgres/base.py:93-145` defines vector migrations 0(extension), 1(vector table), and 2(ANN index). Migration 2's condition at 131-132 is false for `flat`. Sync `PostgresStore.setup`, starting at 1116, honors it at 1157-1158. Async `AsyncPostgresStore.setup`, starting at `postgres/aio.py:227`, does not inspect this condition: its loop at 259-262 proceeds directly to SQL/parameters, then permits only hnsw/ivfflat at 282-285 and raises `ValueError: Invalid index_type for pgvector: flat`. This occurs before the SQL execution and version insertion at 290-293.

Existing receipt `docs/phase0/execution/postgres-probe-17/native/main/async_flat.case.json` SHA256 `442941c72c9c51446b4a76748d3eb2c4d84ee4e79b564128287b00f2ab90b9b2` records precisely aio.py:285, migration2, flat, no embedding calls, ordinary migrations [0,1,2,3], vector migrations [0,1], classification dependency_finding.

Existing sync-flat receipt alongside it, `sync_flat.case.json`, SHA256 `79bcfc55f8749d12854237661a2380046296559672c75ede13517186dd32c241`, records positive classification, four embedding calls (alpha,beta,gamma,query-nearest), nearest alpha score1.0, other scores0.0, ordinary migrations [0,1,2,3], vector migrations [0,1].

## Public paths

1. **Native async setup remains broken:** calling async setup after successful sync setup still finds max vector migration1, retries migration2, and fails. Do not insert a false migration2 row.
2. **No `setup_index=False` exists here:** no source match in selected postgres store package, and no such parameter in constructors (`base.py:758-766`, `aio.py:133-141`) or factories (`base.py:784-792`, `aio.py:177-185`). `aput(index=False)` disables indexing for one item; `index=None` disables semantic configuration and cannot satisfy the vector-flat oracle. Default index kind is hnsw (`base.py:1250`).
3. **Sync setup plus native async runtime is a public-API composition candidate:** use `PostgresStore.setup()` on a fresh case schema, then use `AsyncPostgresStore` with the identical index config and schema through `aput`/`asearch`, without calling async setup. The async constructor/factory never call setup. Native `abatch` (`aio.py:163-173`) executes batches directly. The inherited async methods enqueue operations (`store/base/batch.py:105-154`); the queue calls `abatch` at 365. This source confirms the call path, not successful runtime qualification. The setup docstring says setup MUST be called on first store use (`aio.py:230-232`); it does not expressly document cross-class bootstrap. Therefore do not call this an upstream-guaranteed workaround solely from source.
4. **Sync store exposes public async wrappers:** `PostgresStore` inherits BaseStore (`base.py:668`), whose asearch/aput call `abatch` (`store/base/__init__.py:1129`, `:1226`). `PostgresStore.abatch` (`base.py:1113-1114`) runs `self.batch` through `run_in_executor`. This is another public async-callable interface after sync setup, but is a thread/executor path, not native AsyncPostgresStore qualification. Its runtime/cancellation behavior is separately unverified.

## Additive fifth-case contract and pitfalls

An additional separately named `async_flat_sync_bootstrap` case can test candidate3 without editing vendor bytes/version, using private methods, or fabricating migration records. Preserve the original four cases and their classifications.

- Use the same selected closure and trusted runner entry. Keep synthetic local embeddings, dims3, fields[text], cosine, ann kind flat/vector type vector, existing-extension branch, and $0 paid spend.
- Fresh fifth schema. Public sync Connection plus PostgresStore setup bootstrap only. Record/prove its backend identity and exact search_path, vector type OID, extension provenance, table state, and natural migration lists [0,1,2,3]/[0,1]. Expect no records and no ANN index.
- Close sync connection cleanly. Open independently owned AsyncConnection to the same database; independently set/prove identical search_path and vector type OID. Preserve before/after backend continuity per connection, not equality of distinct sync/async backend PIDs. Prove the tables' OIDs persist from bootstrap to async phase.
- Construct native AsyncPostgresStore with identical index config, perform awaited public aput for alpha/beta/gamma then asearch(query-nearest). Verify the existing exact stored-vector and nearest-score oracle. Do not call native async setup, and explicitly record setup adapter and runtime adapter separately.
- `AsyncPostgresStore` requires an active loop (`aio.py:151`). Its inherited constructor starts a background batching task (`store/base/batch.py:64-81`); destructor cancels it. All scheduled operations must finish before owned connection close. No public batching-task close was found. Native store context exit (`aio.py:395-406`) signals only a started TTL sweeper; it does not close the connection or batching task. Do not start TTL sweeper for this case. Keep bounded whole-process/interruption cleanup evidence and event-loop shutdown behavior explicit.
- Factory `from_conn_string` (`aio.py:177-225`) provides owned connection/pool lifetime with autocommit=True, prepare_threshold=0, dict_row and no setup. It offers no direct connection-options/search_path keyword. Existing direct constructor plus explicit connection lifecycle is a reasonable public path for precise per-case schema/backend instrumentation; factory use is not required to avoid private APIs. A factory alone does not resolve background-batching lifetime.
- New positive evidence would establish only this composition/profile, not repair native async setup or justify four-positive original-matrix acceptance. Leave wider functional qualification/acceptance withheld until its approved criteria are actually met.
