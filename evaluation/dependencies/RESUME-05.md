# Resume the dependency qualification

Read `AGENTS.md`, the approved architecture/contracts, `tasks/STATUS.md` and `docs/phase0/execution/resume-05/REPORT.md` before running experiments. These are evaluation commands. Passing their expected observations does not approve a dependency or implement a product requirement.

Reuse the unchanged candidate lock, retained wheels and native archives described in [RESUME-02](RESUME-02.md). No dependency upgrade is required. Every new output directory must be fresh. Keep the existing historical evidence and manifests.

## Verified tools

| Tool | Repository-path tests | Actual evidence and limits |
|---|---|---|
| [Native notices and linkage](native_notices/README.md) | 24 passed | Three native archives and 71 wheels; 134 ELF members and 119 notices. Thirteen unresolved records remain. Collection exits 2 when findings remain. |
| [PostgreSQL driver and pool](postgres_controls/README.md) | 19 passed | Thirteen expected observations include reproduced upstream defects. SIGTERM cleanup is separately exercised. No RLS, pgvector or production authorization acceptance. |
| [Cache and namespace controls](cache_containment/README.md) | 18 passed | Ten real cache cases and two worker boundary records. Bare serializers and a named-cache fallback execute a harmless print canary. No selected syscall policy or complete containment acceptance. |

Run the behavioral verifier regressions without starting a server or making a provider call.

```sh
python3 -I -B -O evaluation/dependencies/native_notices/test_inventory.py

env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  LD_LIBRARY_PATH=/tmp/raggard-resume-02/native-root/usr/lib/x86_64-linux-gnu \
  /tmp/raggard-resume-02/candidate-venv/bin/python -I -B -O \
  evaluation/dependencies/postgres_controls/test_qualify.py

python3 -I -B -O evaluation/dependencies/cache_containment/test_qualification.py
```

The PostgreSQL verifier tests use process sentinels for input rejection and admission. They do not start a live server. Follow that tool's README for actual private-socket cases or the interruption regression. The cache README specifies strict bubblewrap settings and synthetic controls. A denied sandbox setup is not evidence that those cases passed. Use narrowly scoped approval for the same bounded command if the host denies its private socket or namespace setup.

The [Python SBOM reproduction](../../docs/phase0/execution/resume-05/sbom/README.md) retains an offline 71-component CycloneDX export and adjacent wheel hashes. It excludes native/vendored/runtime/model/image completeness. The tool reviews and integration maps record exact executed source hashes; historical live results are not relabeled as executions of later source revisions.

## Remaining order

Complete dependency security and licensing acceptance, including DiskCache reachability/containment, runtime assets, remaining PostgreSQL/index/replacement checks and exact model/embedding/corpus selection. Keep recursion and product caching disabled. The reference host still requires the approved 32 GiB memory profile; this development host's results are local measurements only.

The OAuth evaluation state is [RG-P0-OAUTH-04](../../docs/phase0/execution/oauth-04/task.json). Reconcile its latest receipt before another sign-in. Do not reuse old links, callbacks or codes. Paid spending remains $0, and authorization/catalog checks do not authorize inference or prove billing settings.

Only after RG-P0-DEPS prerequisites pass may RG-P0-PLATFORM and RG-P0-RUNTIME run against identical frozen fixtures. Stop at RG-GATE-IMPLEMENT for owner acceptance. Do not push, merge, deploy or publish.

## Frozen native advisory replay

The [advisory report](../../docs/phase0/execution/resume-05/native-advisories/REPORT.md) records conditional package matches and unresolved applicability. Its independent review reproduced six outputs without filesystem writes. For a new offline replay, copy the manifest-listed evidence into a fresh temporary directory and follow the retained commands there. The compressed public feed reconstructs a 308 MB XML intermediate under a 512 MiB expansion bound; keep that intermediate out of repository evidence. The manifest authenticates the frozen files, not later modified receipts. No inventory upload or candidate execution is required.
