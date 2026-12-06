# Phase 0 continuation assessment

Recommendation: continue with **RG-P0-DEPS-CACHE-KEYS-05**, a bounded serialized-key qualification using the retained DSPy 3.5.0 / DiskCache 5.6.3 environment. The unit is unblocked engineering work under RG-P0-DEPS. Do not stop the autonomous Phase 0 continuation merely because full dependency acceptance, provider inference and reference benchmarks remain blocked.

This assessment is read-only. It changed only this report, ran no candidate code or previous experiments, installed nothing, made no provider/network calls, and spawned no agents. It uses the current repository receipts, including the successful authorization/catalog receipt and the owner's explicit unverified billing setting. Some narrative STATUS/REPORT text was stale during reading; current receipts and updated backlog take precedence over the older expired-login prose.

## Why this unit is approved and new

- [Architecture approval](/home/mars/Desktop/projects/raggard/docs/phase0/execution/architecture-approval.json:8) explicitly authorizes unblocked empirical Phase 0 work. Approval binds the snapshot's architecture/contract direction; individual ADR files still contain historical `proposed` labels. It does not approve final dependency/runtime selection or security exceptions.
- [RG-P0-DEPS](/home/mars/Desktop/projects/raggard/tasks/backlog.yaml:287) depends only on RG-GATE-ARCH and owns exact-artifact security/compatibility evidence. Its remaining work explicitly includes DiskCache paths beyond the measured response-cache paths. RG-P0-PLATFORM and RG-P0-RUNTIME depend on completion of RG-P0-DEPS; this proposed subunit does not invoke either trial.
- [Current cache observations](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/cache/REPORT.md:9) describe mutations to a **value** followed by `cache.get("victim")`. Ten cases and their independent replay are already complete and must remain historical evidence.
- [Remaining cache work](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/cache/REPORT.md:55) expressly names serialized-key paths. The [reproduction limits](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/README.md:31) confirm they were not tested.
- Exact retained source shows a distinct path: `diskcache.core.Disk.get(key, raw)` unpickles a non-raw key; DSPy's `_RestrictedDisk.get` instead uses `_restricted_load`; `Cache.iterkeys`/iteration and `FanoutCache.__iter__` expose key decoding through actual cache APIs. This is source grounding, not a runtime result.

The inspected three installed source files match the retained [source manifest](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/source-manifest.json): serializer `9ba551038b302e677aec2ac84c0aef8baf15261fe74d3b18a91645d445ef579d`, DiskCache core `a229e61e76025ef476417551681a2a3dff2233bf4ce6901e8b16a395a27d4cdb`, Fanout `1381a4fa9b801ac6a2ab27f8e5894b7554dfd9133583b432f933d2ba0d44969a`. The retained candidate interpreter and `/usr/bin/bwrap` exist. These were SHA-256/file-existence checks, not imports, sandbox smoke tests or behavioral reruns.

## Concrete next unit

**Identifier:** RG-P0-DEPS-CACHE-KEYS-05. **Parent:** RG-P0-DEPS. **Requirements:** CORE-009, CORE-011, CORE-012, HUB-024. **Owner:** one isolated implementation worker; lead owns final integration. Claim ownership before edits, following DEVELOPMENT_PLAN and the existing unit records.

**Owned scope:** a narrow serialized-key case set in `evaluation/dependencies/cache_containment/`, its behavioral verifier regressions, and fresh evidence under `docs/phase0/execution/resume-05/cache-keys/`. Extend the existing domain-specific worker/launcher rather than create another sandbox framework. Preserve the existing default ten value cases and their evidence without rerunning them just to rediscover known observations.

**Prerequisites:** retain the unchanged candidate lock; verify the complete existing source manifest before dispatch and again in the actual child; review the small case-set design; retain the strict launcher, cleared environment, read-only source/runtime binds, private scratch, finite limits, bounded capture and new-child boundary controls. No billing confirmation, model/embedding choice, 32 GiB host, new package, new runtime asset or production worker ADR is needed for this fixed synthetic experiment. If the tool sandbox denies namespace/listener setup, classify it as setup failure and follow the already documented narrowly scoped execution-approval route; do not relax the worker profile or count denial as a pass.

**Bounded verification action:** four fresh single-entry caches: bare Cache, restricted Cache, bare FanoutCache, restricted FanoutCache. In each, write a small ordinary tuple key with a literal primitive value and first verify real key iteration and value lookup. Then change only that owned synthetic row's `key` bytes and `raw=0` in SQLite to the previously reviewed 71-byte fixed print canary. Use actual key iteration (`Cache.iterkeys` and `FanoutCache` iteration), not `cache.get` on a known primitive key and not a direct call to the serializer. Record the precise SQLite row before/after, one-row mutation count, selected serializer class, payload hash, attempted API, returned keys/exception, captured canary output and child boundary record. Keep payload bytes fixed; do not accept arbitrary caller-supplied pickles.

**Expected observations, to be tested rather than asserted:** bare Cache/Fanout key iteration executes the fixed print marker; restricted Cache/Fanout raises the specific deserialization error and emits no marker. A fresh permitted tuple-key control must work in each backend. Missing/empty cases, skipped iteration, wrong `raw` flag, zero/multiple mutated rows, a wrong payload digest, absent control, unexpected disk class or failed worker boundary cannot qualify. Any unexpected upstream behavior is retained as a finding; do not change the oracle to manufacture success.

**Non-goals:** previous value/named-cache experiment replay; arbitrary hostile code; shell/network canaries; mode/filename attacks; symlink/race/exhaustion tests; syscall or cgroup qualification; tenant/revocation acceptance; all-consumer reachability; provider calls; dependency upgrades; product cache/recursion enablement; security exception or legal approval.

**Acceptance:** all four actual key-path observations and their controls are retained against exact input/source hashes; meaningful verifier negative controls fail before correction; focused verifier tests pass; an independent reviewer checks the changed code and replays the new key cases; lead records exact commands, exits, logs, hashes, review findings/resolution and integration evidence. A successful unit establishes only these four observations. DiskCache remains an unresolved advisory and RG-P0-DEPS remains incomplete.

**Planned commands after the case-set option exists and is reviewed** (not existing functionality or executions claimed by this assessment):

```sh
python3 -I -B -O evaluation/dependencies/cache_containment/test_qualification.py

env -i PATH=/usr/bin:/bin LANG=C.UTF-8 timeout --kill-after=2s 75s \
  /usr/bin/python3 -I -B evaluation/dependencies/cache_containment/qualify.py \
  --python /tmp/raggard-resume-02/candidate-venv/bin/python \
  --case-set serialized-keys \
  --evidence-dir /tmp/raggard-resume-05/cache-keys-lab/run-01
```

The exact added option is a proposed interface, not a contract already implemented. The output path must be fresh. Independent review uses a separate fresh evidence directory. Updating affected verifier regressions is necessary validation of the change; it is not repetition of completed actual-artifact experiments.

## Implementation placement and evidence contract

The existing approved design is three independent domain-specific CLIs, explicitly rejecting a generic runner/plugin/call-graph framework: [design synthesis](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/design/synthesis.md). This unit extends the cache CLI only.

Two reasonable placements are:

1. **Preferred: add a small key-specific worker function and key-specific classifier in the existing `worker.py` and `qualify.py`.** Add an explicit `--case-set` choice with historical value cases as the default and `serialized-keys` as the new selection. Reuse `verify_sources`, `FixedPrintCanary`, the strict `launcher`, bounded `capture_child`, `boundary` and fail-closed main outcome aggregation. This keeps four fixed cases alongside the same domain evidence boundary, without making a shared execution framework. Existing value records and classifier stay unchanged.
2. **Alternative: place key fixture/record logic in a sibling `serialized_keys.py` module, dispatched by the existing worker and CLI.** This keeps the original value fixture smaller and permits a separate focused key-test file, at the cost of another import/source-hash surface. It is reasonable if key logic becomes substantial during design. It still must use the same launcher and must not introduce a separate copied CLI/sandbox implementation.

The current value classifier at [qualify.py:40](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/qualify.py:40) requires `storage` and `mode=4`. Those are value-serialization concepts. Do not fabricate them in a key record to satisfy that classifier. Add a separate key record/classifier, with the same outer `case_id`, `attempted_operation`, `permitted_control`, `observed_effect` and outcome vocabulary. The report must identify the selected case set and key-record contract version; the key-set cardinality and IDs are fixed by trusted code, not child-provided declarations.

The key record must distinguish:

- The literal permitted tuple key, its actual round-trip type, enumerated key and retrieved literal value.
- The unique actual SQLite row ID and the pre/post key BLOB type, raw flag, length/hash and mutation count. Key pickle bytes belong in SQLite even when values would be file-backed; do not manufacture inline/file key variants.
- Actual public iteration entry point; selected disk class; payload digest/size; captured stdout; exception; and returned key list. A bare print canary normally returns a single `None` key, represented as `[null]`; the restricted path must terminate with the named deserialization error and no emitted key or canary. Preserve unexpected observations instead of adapting the expected result.
- Boundary/source verification for the same actual child, and explicitly disabled global DSPy memory/disk response caches.

Negative verifier controls should alter each material field, remove/duplicate a case, supply an unrecognized case ID/contract, and demonstrate that missing operation execution cannot count as success. Ensure CLI evidence and exit codes remain `observed=0`, `behavior_mismatch=1`, `setup_failure=2`, including early boundary failures. Independent review must check that the new selector reaches the key worker and classifier, rather than accepting a new label around the old value cases.

Exact source/caller entry points inspected (these are retained candidate files, not Raggard production APIs):

| Entry point | Role in the new case |
|---|---|
| [worker.py:82](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/worker.py:82), `cache_cases` | Existing source check, disabled global caches and real class construction to reuse; current implementation only selects value cases. |
| [worker.py:116](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/worker.py:116), `tampered_read` | Existing value fixture to leave separate; its `mode/value` update and `cache.get` do not exercise serialized keys. |
| [qualify.py:144](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/qualify.py:144), `launcher`; [qualify.py:196](/home/mars/Desktop/projects/raggard/evaluation/dependencies/cache_containment/qualify.py:196), `main` | Existing strict child execution and fixed-case evidence aggregation to extend narrowly. |
| [DiskCache core.py:2205](/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages/diskcache/core.py:2205), `Cache.iterkeys` | Real SQLite-backed Cache key API. Calls selected disk's `get` at lines 2252/2261. |
| [DiskCache fanout.py:535](/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages/diskcache/fanout.py:535), `FanoutCache.__iter__` | Iterates its actual shard Cache objects, reaching `Cache.__iter__` at core.py:2296 and `_iter`'s disk `get` at core.py:2294. |
| [DiskCache core.py:165](/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages/diskcache/core.py:165), `Disk.get` | Bare non-raw key path calls `pickle.load`. |
| [DSPy disk_serialization.py:99](/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages/dspy/clients/disk_serialization.py:99), `_RestrictedDisk.get`; [factory at :231](/tmp/raggard-resume-02/candidate-venv/lib/python3.12/site-packages/dspy/clients/disk_serialization.py:231) | Construct `restricted_disk(frozenset())`; the real non-raw key path calls `_restricted_load`. No allowed custom classes are added. |

No selected application/DSPy caller of key iteration is inferred. This unit measures the exact library path only. Whether an enabled Raggard profile can reach it remains a separate all-consumer question.

## Acceptance boundaries and real blockers

| Remaining item | Classification and consequence |
|---|---|
| OAuth inference | Actual owner/billing gate. [billing-status.json](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/billing-status.json:4) says plan-only settings are unverified, allowance is $0, and inference dispatch is forbidden. [Authorized outcome](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/oauth-authorized-outcome.json) records HTTP 200 token/catalog, `gpt-6.2-sol`, zero response attempts and confirmed cleanup. Authorization is not spending authorization. |
| Reference performance acceptance | Actual environment/owner gate: 14.93 GiB host versus approved 32 GiB reference; no gaming-PC access/specification or protocol revision is provided. This does not prevent a four-case local security fixture. |
| Product distribution/license acceptance | Owner policy decision remains real. Collecting exact component notices, source/build correspondence and obligation evidence remains engineering work. The native collector's 13 unresolved records must not all be relabeled owner blockers. |
| DiskCache and runtime containment | Unfinished security qualification and final enablement gate. [Cache report](/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/cache/REPORT.md:30) truthfully records Seccomp=0 and no aggregate cgroup boundary. These prevent a claim of hostile-code/production containment; they do not forbid the same reviewed fixed print-only canary through a newly measured key path. No hostile-exhaustion or breakout workload is proposed. |
| Remaining PostgreSQL/index/replacement work | Engineering work remains; completed driver/pool observations are partial and include upstream defects. The exact pgvector extension is not retained. No recommendation here to rerun known driver or namespace cases. |
| Platform/runtime bake-offs and production implementation | Explicit task dependencies/acceptance gates remain closed. This unit neither bypasses them nor moves product requirements to implemented. |

Alternatives considered: full containment qualification would require a deployment-specific boundary decision and additional runtime/resource controls; full native/license closure combines several independent unknowns with a real distribution decision; all-consumer cache reachability requires a wider caller inventory and cannot be proved from the previous lexical search alone. The serialized-key unit is smaller and has a direct observable oracle, exact retained inputs, explicit outstanding scope and no owner-dependent prerequisite. It is the single recommended next execution unit.

## Verification performed for this assessment

Read-only `cat`, `sed`, `rg`, `git status --short`, stdlib JSON reads and SHA-256 checks all exited 0. Read AGENTS.md, approved ARCHITECTURE/DEVELOPMENT_PLAN direction and approval record, ADRs 0005/0007, database contract, RG-P0-DEPS/PLATFORM/RUNTIME task/dependency records, STATUS, RESUME-05, resume-05 plan/units/report, native and cache reports/reviews, and the current OAuth/billing receipts. No behavioral tests were executed and no test pass is newly claimed. The inherited native 24 / PostgreSQL 19 / cache 18 counts remain prior recorded evidence. No production requirement or acceptance gate was changed.
