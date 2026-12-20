# DSPy 3.5.0 cache controls and historical test coverage

RG-P0-DEPS-CACHE-24 • 2026-12-18 • OpenSpec 3.1 • CORE-009, CORE-011, CORE-012 and HUB-024

The [approved static follow-up](../containment-scope-06/REPORT.md) after 1.1 compares the exact DSPy wheel with prior tests. The lead owns this inventory and the status, backlog and traceability links. Acceptance for this unit requires matching every Python member and all seven prior scenario identities, separating observed calls from untested paths and independent review. The [host rejection](../resume-05/cache-keys-host-block.json) remains binding. No package import, fixture deserialization, worker, provider or runtime experiment occurred.

## What the tests cover

Paths below start at `dspy/` in the [retained wheel](../dspy-metadata-09/comparison.json). [CACHE-02](../../dependency-results/dspy-cache/README.md) exercised public LM requests and serializer controls. [CACHE-05](../resume-05/cache/REPORT.md) separately observed selected value and namespace behavior. Neither qualifies all users of a shared cache.

| Control and source lines | Evidence boundary |
| --- | --- |
| First read in `__init__.py:62–69` and `clients/__init__.py:61–83` initializes disk and memory caching under a lock. Initialization failure can fall back to memory only. | CACHE-02 observed storage by default. Fallback is untested. Absence of disk writes alone cannot establish absence of caching. |
| `clients/__init__.py:19–57` replaces the global object. `clients/cache.py:115–147,162–187` short-circuits reads and writes when both layers are off. | CACHE-02 late disable left a retained reference readable. Early disable passed direct checks in the [fixture](../../../../evaluation/dependencies/dspy_cache/test_dspy_cache.py). Concurrent reconfiguration remains unverified. |
| `clients/execution.py:106,255–270,489,520–521` separately gates LM response reads and writes. | CACHE-02 covered synchronous, asynchronous and concurrent LM calls with synthetic engines and both global layers disabled. |
| `clients/cache.py:269–306` captures one cache reference per decorated call. `clients/embedding.py:192,204,243–258` selects decorated or unwrapped functions. | Hosted embedding calls in both modes are untested. A call spanning reconfiguration could retain its initial reference. This is a static observation. |
| `dsp/colbertv2.py:23–90` routes GET and POST through aliases to decorated wrappers which call decorated helpers. | Four decorator sites across two retrieval paths. Neither path has a CACHE-02 observation. |
| `clients/cache.py:77–96` conditionally constructs FanoutCache and selects the restricted disk class by default via `clients/disk_serialization.py:231–235`. | Historical serializer and value observations are limited to their tested settings. They cannot establish universal containment. |
| `clients/cache.py:198–218` has separate memory save and load operations. Loading requires explicit opt-in and enabled memory caching. | No direct invocation of these methods found elsewhere in the wheel's Python sources. External callers and dynamic access remain unknown. Neither operation is qualified. |
| `primitives/python_interpreter.py:292,384–408,474–481` and `primitives/sandbox_bundle.py:84–99` use a separate sandbox flag and Deno directory handling. | Disabling sandbox caching still permits temporary bundle files. LM tests establish no interpreter storage or cleanup guarantee. |
| `utils/caching.py:5–21` supplies the directory root also used by `clients/utils_finetune.py:65`. | The fine-tuning directory is separate from response caching. Storage behavior is untested. |

**3.1 remains open.** These are source references, not a complete runtime call graph. Dynamic callers, external integrations, other distributions and OS isolation remain outside this check. Keep product caching and recursion disabled. The next runtime review needs an explicitly permitted executable scope and verified inputs under the [security policy](../../../../SECURITY.md). No serialized-key work is proposed.

## Reproduction and review

At Git revision `09e03f380ed0d3e47e9f6dba78f428cf28fc8ae4`, the [manifest](../resume-05/cache-review/frozen-source/source-manifest.json) Git blob SHA-256 was `5ae1ce9ec612ff879f6acfd6a833054b98b293943be30c0fd159a44926fb2905`. Wheel SHA-256 was `4e7b7eb62058b614f8debcbd907aa4252b539fccd555b077068b050141ab6fdd`. All 281 ZIP names were unique. All 268 Python member hashes matched. Seven historical outputs matched the DSPy and DiskCache wheel hashes and source counts. DiskCache bytes were not reverified. A native Codex reviewer independently confirmed DSPy member identity, the seven DSPy bindings and the distinction between LM, decorated, memory and interpreter paths.

Run from the repository root in PowerShell with the retained archive at the indicated temporary path. The search locates review candidates in 11 files. Read surrounding definitions and aliases before assigning test coverage.

```powershell
@'
from pathlib import Path
from hashlib import sha256
import json, os, re, zipfile

wheel = Path(os.environ["TEMP"]) / "rg-metadata09/dspy-3.5.0-py3-none-any.whl"
root = Path("docs/phase0")
source = root / "execution/resume-05/cache-review/frozen-source/source-manifest.json"
pins = json.loads(source.read_bytes())
assert sha256(wheel.read_bytes()).hexdigest() == pins["dspy"]["wheel_sha256"]
with zipfile.ZipFile(wheel) as archive:
    names = archive.namelist()
    assert len(names) == len(set(names)) == 281
    files = {n: archive.read(n) for n in names if n.endswith(".py")}
assert len(files) == 268
assert {n: sha256(b).hexdigest() for n, b in files.items()} == pins["dspy"]["members"]
logs = list((root / "dependency-results/dspy-cache/run-05").glob("*.stdout.json"))
assert len(logs) == 7
for log in logs:
    verified = json.loads(log.read_bytes())["artifacts"]["verified_sources"]
    for package in ("dspy", "diskcache"):
        assert verified[package]["wheel_sha256"] == pins[package]["wheel_sha256"]
        assert verified[package]["member_count"] == len(pins[package]["members"])
pattern = r"diskcache|dspy\.cache|_get_dspy_cache|@request_cache|configure_cache|memory_cache|sandbox_cache|DSPY_CACHEDIR|DENO_DIR"
for name, data in files.items():
    hits = [i for i, line in enumerate(data.decode().splitlines(), 1) if re.search(pattern, line)]
    if hits:
        print(name, hits)
'@ | python -I -B -
```
