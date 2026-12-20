# Development benchmark on the current machine

RG-P0-DEPS 5.2. The owner authorized preparation and independent review of an alternative development protocol on 20 December 2026. The [release thresholds](../../evaluation-strategy.md) are unchanged. This proposal extends the [transfer procedure](../local-protocol.md). No alternative acceptance measurement is approved by this document.

## Choose one environment per run

Use the existing [Windows baseline](../../platform-results/README.md) for Nexus and the [Ubuntu guest inventory](../assets-49b/REPORT.md#reference-host-decision) for Linux-only adapters. Keep the observations in different series.

| Input | Windows development | Ubuntu 24.04.5 WSL2 development | Reference |
| --- | --- | --- | --- |
| Platform | Windows 10.0.26300 | Linux guest | Linux |
| CPU | 24 logical processors | 24 available processors | 8 vCPUs |
| Memory | 34,278,797,312 bytes | 16,332,960 KiB | 32 GiB |
| Storage | Unverified | Unverified | SSD |
| Connection | Local shell | Existing local WSL session | Pending |
| Initial workload | 12 existing cases | Same portability control after input verification | 100,000 spans, ten concurrent simple queries |

Record OS, CPU allocation, RAM, free storage, device class, load and runtime versions before each run. Invalidate a comparison if a host or input changes mid-run. Do not resize the guest, combine host and guest resources, copy production files or access cloud services.

## Protocol for independent review

1. Reuse the existing 12-case evidence while unchanged. For a changed host or engine, replay the Windows control with `node evaluation/platform_bakeoff/run.mjs` in its prepared checkout. On a qualified guest, replay only after matching the offline model, dependencies, permissions and manifest. Require the same evidence identities, locators, denials and hashes before timing.
2. Use the [90 tuning cases](tune-manifest.json) for functional work after review. The published draft exposes a 30-case worksheet and a reproducible seed. Generate new private, disjoint families with a fresh seed before any scored freeze. Exclude these drafts and their families from acceptance scoring. Before a candidate comparison, require approved inputs, adjudicated labels, frozen splits and an isolated namespace per engine. Match model, embedding, permission sets, budgets and snapshot digests. Until then, limit observations to development controls.
3. Start at one client. For a larger local stress test, prepare 10,000 normalized synthetic spans, retain the input digest, then try one and four clients separately. Count spans after normalization. Never multiply observations by CPU count or extrapolate to the reference workload. Stop on paging pressure, resource exhaustion, policy mismatch or missing evidence. Keep incomplete observations with their failure reason.
4. For each candidate and concurrency, run three rounds in rotating order. For each round start a fresh process and empty derived index, time setup separately, and record the first pass as process cold. Then run one untimed warmup and five measured passes without restarting. Record that the OS file cache is uncontrolled. Keep optional product caching and recursion off. Replay withdrawals between passes and stop on any disclosure.
5. Retain raw per-case status, ranked IDs, citations, shared budget use, CPU, peak memory, index time, connector time, embedding time, retrieval time, generation time, dispatches and wall time. Use a monotonic clock. Report per-round median, nearest-rank p95, range, sample count and timeout fraction. Count timeouts as failures and report elapsed time as a lower bound. Preserve paired source families and record bootstrap seeds for comparisons. Report Wilson intervals for binary rates.
6. Obtain separate acceptance evidence on the reference host with the full strategy, including the separate million-span study. A local test cannot pass the reference gate. A host substitution requires a separately reviewed and explicitly approved protocol revision.

No new timing, scaling or release result was collected here. Verify against the two linked hardware records before scheduling any run.
