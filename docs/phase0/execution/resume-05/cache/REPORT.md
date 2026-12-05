# RG-P0-DEPS-CACHE-05 results

The bounded experiment observed ten real cache outcomes and two namespace boundary records. The final run exited 0. This adds evidence to CORE-009, CORE-011, CORE-012 and HUB-024 under RG-P0-DEPS. It completes no production requirement and grants no DiskCache waiver.

The final live records are in `run-03-approved/evidence.json` and its four ASCII output files. They retain the exact CLI hash used by that run. A later review correction changes the early-failure exit mapping and report metadata, as described below. `execution-receipts.json` records the outer commands, execution contexts and actual completion codes. The source inventory verifies the same 276 source files retained by the earlier cache work. The actual cache child repeats the source checks before importing DSPy and DiskCache. Global DSPy disk and memory response caches remain disabled.

## Cache observations

Each case first writes and reads the literal value `{"synthetic": [1, "two", null]}` through the real cache API. The fixture then changes the single synthetic SQLite entry to a 71-byte pickle that can only call `print` with a fixed marker. File-backed cases replace the generated value file. The real `cache.get` then reads the tampered entry.

| Cases | Observed effect |
|---|---|
| Bare Cache, inline and file-backed | Both execute the fixed print canary. |
| Restricted Cache, inline and file-backed | Both raise `DeserializationError`. Neither prints the marker. |
| Bare FanoutCache, inline and file-backed | Both execute the fixed print canary. |
| Restricted FanoutCache, inline and file-backed | Both raise `DeserializationError`. Neither prints the marker. |
| Named FanoutCache with inherited serializer | Retains `RestrictedDisk` and rejects the canary. |
| Named FanoutCache with explicit `disk=RestrictedDisk` | Uses bare `diskcache.core.Disk` and executes the canary. |

The last result confirms the exact DiskCache 5.6.3 factory behavior at `diskcache/fanout.py:610`. The code chooses `self._disk if disk is None else Disk`. It does not use the supplied explicit class. This is a direct synthetic API observation. No selected DSPy caller of that named-cache factory is established. The normal inspected DSPy response-cache constructor is a different path. The advisory remains unresolved.

Every cache record includes the permitted value, actual SQLite row before and after tampering, row count, storage mode, filename when present, observed disk class, payload digest, exception and captured canary output. Canary payload SHA-256 is `310aadfb6766e1988edaa002362c9aafd2135eeb42e7c9a10d4b18a72f96f62f`.

## Boundary observations

The preliminary worker and the actual cache worker have distinct network, mount, PID, user, IPC and UTS namespace identities from the parent. Both run with UID and GID 1000, zero recorded capabilities and `NoNewPrivs=1`. The fixture and root reject writes with `EROFS`. Allowed scratch writes succeed. The parent reads its synthetic outside file, and both children receive `FileNotFoundError` for that path. The parent sentinel remains unchanged.

The host loopback listener returns its literal synthetic value to the parent. Both children receive `ECONNREFUSED` when connecting to the same endpoint. Each child also starts and communicates with its own loopback listener, so universal socket denial cannot satisfy the control. The child route table has no routes. The fixture addresses only loopback.

Both children record the configured finite rlimits and read-only mounts. Scratch is a separate 32 MiB tmpfs. There is no selected syscall filter. The actual children report `Seccomp=0` and zero seccomp filters. There is no aggregate cgroup resource boundary, and `RLIMIT_NPROC` is a shared real-UID limit. No hostile process, syscall, exhaustion, cleanup-after-crash or broker-budget suite ran. These observations are a narrow OS namespace experiment, not production containment acceptance.

## Verification and history

- `verifier-red.json` records eight cache classifier tests with nine failing subcases against the initial always-observed classifier.
- `boundary-verifier-red.json` records fourteen tests with nine failing boundary subcases before the boundary classifier was implemented.
- `readonly-verifier-red.json` records fifteen tests with two failing read-only subcases before those conditions were required.
- `verifier-final-green.json` records fifteen passing tests under normal and optimized Python.
- `verifier-capture-green.json` records seventeen passing tests under normal and optimized Python before independent review. The added checks observe actual stdout, stderr and excess-output cutoff. At that handoff, the CLI, worker and source manifest matched the final live run. The later exit correction has separate hashes and verification evidence.
- `run-01-sandbox` exited 2 after the tool sandbox denied creation of the parent's synthetic listener. No child or pickle case ran.
- `run-02-approved` exited 0 and established the initial cases. Its root tmpfs was writable. That intermediate result is retained as history.
- `run-03-approved` exited 0 after adding a read-only root and device directory and repeating boundary controls in the actual cache child. Its two children exited 0 in 0.119 and 2.161 seconds. Both stderr records are empty.

## Independent review correction

The reviewer found that a preliminary boundary classified as `setup_failure` was persisted correctly but returned CLI exit 1. The corrected branch maps that status to exit 2. Behavioral mismatches still return exit 1. `review-input-exit-contract-result.json` retains the independent reproduction.

The durable regression runs the real command entry point with injected boundary output and synthetic sockets. It checks both the persisted outcome and the returned exit. It supplies no OS namespace or cache-runtime evidence. `exit-contract-red.json` records 18 tests with the intended `1 != 2` failure. `exit-contract-green.json` records all 18 tests passing under normal and optimized Python after the one-line mapping correction.

The reviewer also demonstrated that 131072 invalid UTF-8 bytes become 393216 bytes when replacement text is saved as UTF-8. `review-input-invalid-utf8-capture.json` retains that observation. Capture still retains at most 131072 raw pipe bytes across both streams. The report now calls this `capture_raw_pipe_bytes` and separately records `capture_retained_utf8_text_bytes_max` as 393216. The reproduction guide states the replacement-decoding policy. Historical `capture_bytes` fields mean raw pipe bytes. Actual ASCII worker output is unchanged.

The worker, launcher, source checks and capture algorithm did not change. No new live replay was needed for the early-failure mapping and metadata clarification. Historical run records and their hashes remain unchanged. `review-handoff-verification.json` distinguishes the original live CLI hash from the corrected CLI hash. The old frozen manifest is retained as `artifact-manifest-before-review.json`.

The implementation follows the lead's selected independent-domain design. No shared evaluation framework or runtime dependency was added. Model the Domain shaped the fixed case records and separate outcome states. Test Behavior, Not Implementation led to real SQLite tampering and literal positive controls. Prove It Works led to actual child namespace and effect records. The lead still owns independent re-review and integration.

Remaining work includes serialized-key paths, mode and filename attacks, symlink and root-replacement races, trusted-class policy, allocation limits, all-consumer reachability, tenant and revocation controls, runtime asset closure and a deployment-specific worker ADR. RLM and product caching remain disabled.
