# Native and notice evidence

Use [Native-37](../../../docs/phase0/execution/native-37/REPORT.md#replay) to verify the selected wheel and source publication signatures offline. Publication evidence and linked-library evidence are separate checks.

For the current bundled installer review, use the [Native-35 offline replay](../../../docs/phase0/execution/native-35/REPORT.md#replay). It builds a separate source notice ZIP from pinned archives. The collector below documents the historical baseline.

`inventory.py` is the bounded RG-P0-DEPS-NATIVE-05 collector. It reads the retained three PostgreSQL/libpq archives and 71-wheel inventory. It does not install packages, import candidate code, load native libraries, invoke `ldd`, start services, or grant dependency or distribution approval.

From the repository root, use a fresh output directory:

```sh
python3 -I -B -O evaluation/dependencies/native_notices/test_inventory.py
python3 -I -B -O evaluation/dependencies/native_notices/inventory.py \
  --archives /tmp/raggard-resume-02/native-archives \
  --native-root /tmp/raggard-resume-02/native-root \
  --native-manifest docs/phase0/execution/resume-02/native-artifacts.json \
  --wheel-inventory docs/phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json \
  --wheels /tmp/raggard-resume-02/artifacts/wheels \
  --evidence-dir /tmp/raggard-native-reproduction-05
```

The tests exit 0. The collector exits **2** when collection completes with unresolved qualification findings. Exit 1 means invalid input, an inspection failure, or incomplete collection. Existing output directories are never overwritten. Check `inventory.json`, its `status`, and retained commands; an exit code alone is not dependency acceptance.

Both input manifests are pinned by their previously reviewed SHA-256 values. A missing package, empty record list, or edited declaration cannot silently reduce the retained profile. Changing the profile requires an explicit reviewed code/input change. Every archive is hashed before use. Relevant extracted native-root files must match archive bytes. Wheel notice hashes are checked against the retained inventory; this command supplements the prior WHEEL/RECORD qualification instead of reimplementing it.

The collector bounds regular input/member sizes, archive member counts, expanded sizes, child output, and tool time. It rejects traversal, duplicate member names, unsafe archive links, and linked artifact inputs. `dpkg-deb` receives a private verified copy. Tar and ZIP contents remain inert. Only verified ELF bytes are copied to a private temporary file for `readelf -d`. Extracted library symlinks are checked within the supplied native root. Other safe archive links are reported without following them.

Each native member retains its archive identity, byte hash, direct `DT_NEEDED` entries, and command index. Loader-cache records are candidates, including architecture flags; they do not establish loader precedence, architecture compatibility, or runtime linkage. Host files are bounded to `/lib`, `/lib64`, `/usr/lib`, and `/usr/lib64` after resolution. Other candidates remain unresolved. Host ownership is observed with `dpkg-query`; diversion records remain separate. Copyright texts retain their source-package context and do not imply every listed source file occurs in a binary.

License expressions are preserved verbatim, including `AND`/`OR`. DSPy's embedded lm15 and model-metadata provenance is recorded as a wheel declaration, without claiming source correspondence. Missing sqlite-vec wheel notices remain missing despite the separate source-license supplement.

Raw text command output and hashes are retained. Temporary unpacked tar streams and verified binary copies are not retained; their records explicitly mark ephemeral output. They are reproducible from the exact input archives. There is no complete SBOM, advisory scan, static-link closure, source/build correspondence, legal approval, or runtime containment claim.

The recorded unit and its failing controls are under `docs/phase0/execution/resume-05/native/`. The original six-case baseline reproduced three failures. The real-run diversion regression reproduced one failure against its preserved version. Final tests include real `dpkg-deb` and `readelf` on synthetic archive contents, with `/usr/bin/true` used only as inert ELF fixture bytes.
