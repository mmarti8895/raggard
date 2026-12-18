# PostgreSQL evaluation on the local WSL2 host

Use Ubuntu 24.04 amd64, account `raggard` (999:989) and the private Linux directory `/home/raggard/pg29`. The [WSL manifest](../../../eval/manifests/postgresql-wsl.json) binds this machine's reviewed inputs. Use the original [Linux profile](README.md) on its own host. No system service or public listener is needed.

From PowerShell at the repository root, enter the existing distribution.

```powershell
wsl.exe -d Ubuntu-24.04 -u raggard
```

## Verify the staged copy

The copy is already staged. Run the following from the mounted repository root in WSL. A different account, changed interpreter, new installation metadata or updated source requires rechecking the profile. Do not replace pins with observed hashes to make a check pass.

```sh
python3 -B -m unittest evaluation.dependencies.postgres_controls.test_wsl_profile
python3 -I -B -S - <<'PY'
import pathlib, runpy, tempfile
stage = runpy.run_path('evaluation/dependencies/postgres_controls/wsl_profile.py')['stage']
root = pathlib.Path('/home/raggard/pg29')
with tempfile.TemporaryDirectory() as temp:
    fresh = pathlib.Path(temp) / 'verified'
    stage(fresh)
    for file in fresh.rglob('*'):
        if file.is_file() and file.read_bytes() != (root / file.relative_to(fresh)).read_bytes():
            raise SystemExit(f'Staged file mismatch: {file.name}')
PY
```

For a new copy on this exact host, call `stage(root)` instead of the temporary-directory block only when the destination is absent. The helper validates every input and output before creating the directory. It never installs packages. The private native tree at `.local/postgresql-16.16/root` must be restored separately from the exact three PGDG archives according to the [alias contract](PGDG16-ALIAS-CONTRACT.md).

## Recover transient inputs

Use a single WSL session. If the four input roots under /tmp are intact, skip extraction. If all four are absent after a reboot, run the following in Bash. It verifies the local archive before restoring the two Python environments, wheels, package archives and combined prefix. It contains no database clusters. Partial or conflicting roots must be inspected separately.

```bash
(
  set -eu
  cd /home/raggard/pg29
  test "$(id -u):$(id -g)" = 999:989
  echo '84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da  wsl29-inputs.tar.gz' | sha256sum -c -
  umask 077
  mkdir /tmp/raggard-pg-{local-01,profile-03,namespace-04,index-13}
  tar --keep-old-files -xzpf wsl29-inputs.tar.gz -C /tmp
)
```

For a rebuild without the local archive use the [driver selection](../../../docs/phase0/execution/postgres-profile-03/python-selection.json) and [namespace selection](../../../docs/phase0/execution/postgres-namespace-11/closure.json) in their respective private roots. Match each filename, size and SHA-256 before use. The manifest records the wheel modification times in nanoseconds used for uv's timestamp metadata. Set them before installation. Use the exact uv 0.11.8 and [installation parameters](../../../docs/phase0/execution/postgres-wsl-29/REPORT.md). If rebuilding the combined prefix, use the recorded prepare command only when the prefix is absent.

## Preflight and execution

Run from the private copy. Use a fresh run name each time. The commands below verify inputs without starting a database.

```bash
(
  set -eu
  cd /home/raggard/pg29
  for dir in /tmp/raggard-resume-02 /tmp/raggard-pg-index-14; do
    if [[ ! -e "$dir" ]]; then mkdir -m 700 "$dir"; fi
    test ! -L "$dir"
    test "$(stat -c %u:%a "$dir")" = 999:700
  done
  ctrl=evaluation/dependencies/postgres_controls
  clean=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S)
  run=/tmp/raggard-resume-02/pgdg16-namespace-index13-check-$$
  "${clean[@]}" "$ctrl/qualify.py" --profile pgdg16-alias \
    --native-root "$PWD/.local/postgresql-16.16/root" \
    --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
    --wheel-directory /tmp/raggard-pg-profile-03/wheels \
    --python-environment /tmp/raggard-pg-profile-03/venv --preflight-only
  "${clean[@]}" "$ctrl/namespace.py" --run "$run-ns" --preflight-only
  "${clean[@]}" "$ctrl/index.py" --run "$run-index" --preflight-only
)
```

Only after all three pass, use [the recorded commands](../../../docs/phase0/execution/postgres-wsl-29/runs.json) with their exact clean environment and fresh run and evidence directory names. Run one at a time. Check shutdown and process ownership before continuing. Do not reuse an old evidence directory. Use only synthetic local evaluation data. The signal observers measure specific interruption points. No production, billing, security or reference-host acceptance follows.
