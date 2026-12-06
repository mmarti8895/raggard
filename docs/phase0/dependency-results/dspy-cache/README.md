# RG-P0-DEPS-CACHE-02 evidence

The final fixture verifies disabled response-cache behavior on exact DSPy 3.5.0 and DiskCache 5.6.3. It exercises real public LM sync, async and concurrent paths through custom in-memory engines. The LM keeps cache=True, so real cache lookup/store paths execute. There are no provider calls, credentials or recursive interpreter calls.

The task contributes to CORE-009, CORE-011, CORE-012 and HUB-024. It does not complete those requirements or RG-P0-DEPS. All files are in the assigned temporary ownership directory. The lead owns repository integration and independent review.

## Final results

run-05/evidence.json and its referenced stdout/stderr records are the final matching execution evidence. The runner exited 0 because every expected scenario outcome was observed.

| Scenario | Child exit | Observed result |
|---|---:|---|
| default | 1 | Two identical public LM requests returned sync-1 twice. One engine dispatch occurred. The cache-absence assertion failed after real SQLite/cache activity. |
| late-disable | 1 | A cache created before disabling remained readable through its retained reference. Subsequent public LM calls returned sync-1 and sync-2. The cache-absence assertion failed. |
| disabled-sync | 0 | Two public LM calls returned sync-1 and sync-2 with no observed cache storage. |
| disabled-async | 0 | Two public LM calls returned async-1 and async-2 with no observed cache storage. |
| disabled-concurrent-sync | 0 | Four barrier-released public LM calls returned four distinct literal results. |
| disabled-concurrent-async | 0 | Four event-released public LM calls returned four distinct literal results. |
| serializer | 0 | Primitive data round-tripped. Untrusted function/class state hooks were rejected. An explicitly allowlisted class ran its harmless in-memory state hook. |

The two control failures are intentional. An import failure, timeout or unrelated error cannot satisfy their oracle. The same cache_disabled_invariant assertion appears in controls and disabled-cache cases.

Before importing DSPy, the fixture verifies versions and hashes of 268 DSPy Python source files, seven DiskCache Python source files and urllib3/util/connection.py. source-manifest.json records the exact wheel hashes. The lead provisioned the 71-package environment from the unchanged candidate.lock. This experiment does not verify every installed transitive source file itself.

review-f2/gates-normal.json and review-f2/gates-optimized.json record 15 additional fixture checks under normal and optimized Python. They cover valid source bytes, wrong source/version, a valid denied probe, one-property probe mismatches, process creation and absence of a DSPy import during source-gate checks. Synthetic stack records isolate the classifier without making socket calls. The original gate-controls.json is retained as pre-review evidence. Gate tests are not OS containment evidence.

## Syscall observation

run-05-syscalls.log retains file/network syscall metadata for the same seven scenarios. run-05-trace-summary.json records its hash and counts. Each disabled case and the serializer case issued only two cache-path stat checks. No cache-path opens or mutations occurred. Each default/late-disable control issued 211 cache-path openat calls, 17 mkdir calls and 96 unlink calls. Controls used actual SQLite databases.

No network syscall containing an AF_INET or AF_INET6 endpoint appeared in the trace. Local activity includes 16 failed AF_UNIX connections to the absent /var/run/nscd/socket and asyncio socketpair wakeups. Python audit hooks do not mediate every native libc operation. This observation therefore cannot establish OS sandbox enforcement or general egress containment.

Every scenario records one denied urllib3 import-time socket.bind probe. Exact arguments are address ["::1", 0], family 10, type 1 and protocol 0. The call originates in the hash-verified urllib3 2.8.0 _has_ipv6 function. The audit hook raises before bind, and urllib3 catches the exception. The classification records a blocked capability probe. It does not permit bind or allow a provider transfer. Any phase, source, function or argument mismatch fails the fixture.

The urllib3 wheel SHA-256 is 0cf3cae568d36aa9576b28dfb35f11328f1cb974ca7647d9475ebb86c75ac6e3. The connection.py SHA-256 is 2633bbdb69731e5ccb5cf4e4afd65605d86c7979cc5633126f50c92d5ad74a74.

## Independent review correction F2

The reviewer found that summarize_trace.py used Python assert statements for acceptance. Python -O removed those checks. The retained failing-before CLI experiment accepted six forbidden cases under -O, giving 10 of 16 expected outcomes. The corrected checker raises explicit errors. All 16 normal/optimized CLI cases now pass. Positive cases cover a cache-free trace and a real-open control. Negative cases cover forbidden opens, absent control effects, absent control opens and IPv4/IPv6 traffic.

The gate helper also replaced optimization-sensitive assertions. Each negative now changes one property from a valid exact denied-probe baseline. Ten mutations independently remove a discriminator, aggregate check or denial behavior in disposable fixture copies. All 20 normal/optimized mutation runs fail with the intended AssertionError. The main fixture and its actual network guard are unchanged.

review-f2/F2-resolution.json records the commands and results. review-f2/red, review-f2/green and review-f2/mutation-checks-final retain raw evidence. The corrected checker also accepts the original run-05 syscall trace under -O. No new public LM run is needed because test_dspy_cache.py, runner.py and source-manifest.json retain the hashes used by run-05.

## Reproduction

Use the source files together with source-manifest.json. Supply an isolated exact environment reconstructed from the retained candidate.lock. The output directory must be new.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 python3 -I -B runner.py \
  --python /tmp/raggard-resume-02/candidate-venv/bin/python \
  --evidence-dir /tmp/raggard-cache-reproduction

env -i PATH=/usr/bin:/bin LANG=C.UTF-8 timeout 15 \
  /tmp/raggard-resume-02/candidate-venv/bin/python -I -B test_fixture_gates.py

python3 -I -B summarize_trace.py \
  --trace run-05-syscalls.log --evidence run-05/evidence.json
```

The final trace command and exit status are in verification.json. The trace wrapper imposed 55 seconds and a 64 MiB trace/file bound. Each scenario imposed 20 CPU seconds, 2 GiB address space, 16 MiB file size, 128 descriptors and a 40-second alarm. The runner imposed a 45-second child timeout. These bounds belong to the synthetic experiment and do not define a production profile.

The sandboxed standard-library asyncio.to_thread control timed out after 10 seconds with exit 124. The same sanitized control in the approved execution context returned 42 and exited 0. The dependency runs used that approved context. thread-control-sandbox.json and thread-control-approved.json retain this distinction.

## Diagnostic history

controls-01 and diagnostic-02 retain an overbroad initial no-network-attempt assertion failure. That assertion counted the blocked urllib3 capability probe. The network guard was never removed or relaxed. run-03 and run-04 are intermediate successes before the classification was narrowed further. Their recorded source hashes differ from the final fixture. They are historical diagnostics only. Use run-05 for the final result.

## Remaining gates

DiskCache remains flagged under the retained advisory. No exception or waiver is granted. These tests do not qualify hostile cache-database tampering, file-backed serializer paths, allowed OpenAI classes, memory-cache loading, resource exhaustion, cache authorization, tenant/node revocation, credentials, prompt-injection resistance, audit durability or real worker OS isolation. Caches outside the exercised response-cache paths remain out of scope. Recursion and product caching remain disabled.

Model the Domain shaped the fresh-process scenario record. Test Behavior, Not Implementation shaped the public LM literal-result assertions and real default-cache controls. Prove It Works shaped exact-source checks, retained failing controls and matching syscall-observed execution. Independent review is delegated to the lead's fresh reviewer and was not performed by this author.
