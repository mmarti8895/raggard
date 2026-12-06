# Local PostgreSQL installation

PostgreSQL **16.16** is installed under `.local/postgresql-16.16/` in this repository. The final synthetic smoke run passed and stopped its owned server. The prefix is ignored by Git and private to the current OS user. No system PostgreSQL package or service was registered.

The owner explicitly authorized local installation. [ADR 0008](../../../adr/0008-postgresql-local-evaluation.md) records the proposed qualification baseline and alternatives. The older Ubuntu 16.15 artifact remains unresolved. OpenSpec `rg-p0-deps` is still **3/17**, with task 2.2 unchecked. This bounded installation does not complete the old-artifact disposition, driver/pool qualification or production adoption.

## Authentication and installation

The official PostgreSQL key fingerprint is `B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8`. GPG verified the Noble PGDG InRelease signature. Both compressed indexes match its SHA-256 and size records. Server, client and libpq archives match the authenticated index fields and are all `16.16-1.pgdg24.04+1`, amd64. The version-16 component supplies matching libpq rather than the main component's newer-major library.

The [metadata](metadata/authentication.json), [selected packages](metadata/selected-packages.json) and [archive checks](metadata/archive-checks.json) preserve the chain. Archive inspection rejected escaping paths, special files and set-id members before extraction. No package maintainer script ran. The [extraction receipt](extraction.json) and [installed-file manifest](installed-files.json) record the local bytes. [Notices](notices.json) retain all three copyright records.

Default-sandbox DNS was unavailable. The same bounded public downloads succeeded through the normal approved network-escalation mechanism. No credential store, model provider or paid service was accessed.

## Observed verification

The pre-install smoke command failed because the candidate was absent. The [first installed run](smoke-01/result.json) initialized the cluster but could not bind its private Unix socket under sandbox restrictions. It failed and cleaned up. The [second run](smoke-02/result.json) used approved execution access and passed.

The lead then tightened scalar, configuration and version checks from substring matching to exact equality. The [final run](smoke-03/result.json) passed all 11 scenario steps plus final shutdown. [Source binding](smoke-source-binding.json) ties that run to the final script; earlier runs are not relabeled.

- Exact server version and successful cluster initialization.
- Private Unix socket and mode 0700 data/socket directories.
- SQL result exactly `42`; server version number `160016`, empty listen_addresses and JIT off.
- A distinct existing LOGIN role is rejected by peer authentication from the current OS user.
- Synthetic value `42` survives a clean server restart.
- Final shutdown succeeds; owned postmaster PID file and Unix socket are absent.

The server used finite CPU, address-space, descriptor, file-size, connection and SQL-time limits. These are bounded smoke controls, not production syscall, tenant or network containment. SIGTERM cleanup handling exists but was not separately fault-injected. No separate TCP-denial experiment is claimed; the live configuration observation establishes listen_addresses is empty.

[Loader observations](loader-observations.json) show no unresolved direct loader dependency for postgres or psql and bind selected host-library bytes. [Packaging limits](packaging-limits.json) records installed libllvm19 and absent Debian management helpers. Full transitive, optional-extension, license and advisory closure remains pending. No historical 16.15 qualifier was bypassed or rerun under false identity.

## Reproduce the bounded smoke

Use a fresh output directory. The command creates synthetic data, starts a private socket, runs checks and stops its own server. It refuses an existing output directory. On this host the private socket requires the normal approved execution context.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  timeout --signal=INT --kill-after=20s 150s \
  python3 -I -B docs/phase0/execution/postgres-local-01/smoke.py \
  /tmp/raggard-postgresql-new-smoke
```

The retained binaries are under `.local/postgresql-16.16/root/usr/lib/postgresql/16/bin`; the matching libpq directory is `.local/postgresql-16.16/root/usr/lib/x86_64-linux-gnu`. These require an explicit environment as shown in the smoke source. No background development database is left running.

Pstack Prove It Works guided the live SQL, authentication, persistence and cleanup observations. Native dependency/security specialists independently reviewed package provenance and execution controls. The next qualification step is the proposed 16.16 manifest/contract change with affected behavioral regressions. Approval and complete dependency acceptance remain separate.
