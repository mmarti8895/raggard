# Source notice supplement for the installer review

RG-P0-DEPS-NATIVE-35 · December 18, 2026 · base 0ef43a3 · CORE-009, CORE-011, CORE-012 and HUB-024. Task 2.4 remains open. This check follows 1.1, 2.1 and the [Native-34 bundle review](../native-34/REPORT.md).

The [offline builder](../../../../evaluation/dependencies/notice_supplement.py) writes only to memory. The local review copy is `%LOCALAPPDATA%/Raggard/qualification/native-35/source-review.zip`. The original 130-file ZIP remains unchanged. No installer was produced or published.

| Category | Files | Evidence |
| --- | ---: | --- |
| Rust crates | 344 | [Inventory](../native-33/wheel-native.json) from 186 verified crate archives. Preserve nested paths. |
| Python source distributions | 64 | [Twelve input archives](../native-33/sources.json) including vendored xxhash and zstandard notices. |
| Upstream wit-bindgen | 3 | [Revision-specific files](../native-33/wit-notices.json) for wit-bindgen-rt 0.39.0, which had no matching notice filename. |
| Possible build inputs | 2 | [libffi and libyaml](../native-33/build-inputs.json). Exclude CI workflows from the notice set. |
| Embedded header | 1 | First comment through the closing delimiter in orjson-3.13.0/include/yyjson/yyjson.h. The filename search missed these 1,248 bytes. |

The 414 paths contain 128 distinct byte sequences. Keep matching texts under their original component paths for attribution. The sorted ZIP is 2,121,340 bytes with SHA-256 `18d5fb7e4fb893c4c6444d98565aa87c009ae8aaa82c39c61d6252fef008ad9c`. Native-33 manifests are pinned after LF normalization. Archives and notice contents use their original bytes.

## Replay

Use Python 3.13.2 and the [Native-33 offline inputs and environment variables](../native-33/REPORT.md#replay). In RG_NATIVE_SOURCES place the two candidate archives named libffi.tag.gz and libyaml.tag.gz from build-inputs.json. Save the three files from wit-notices.json under native-35 using the URL basenames. The builder verifies hashes locally without importing candidate packages. Run from the repository root in PowerShell.

~~~powershell
$env:RG_QUALIFICATION = Join-Path $env:LOCALAPPDATA 'Raggard/qualification'
$env:COVERAGE_FILE = Join-Path $env:TEMP 'rg35.coverage'
$uv = @('run','--no-project','--offline','--with','packaging==26.4','--with','jsonschema==4.26.0','--with','coverage','python')
uv @uv -m coverage run --branch -m unittest evaluation.dependencies.verify_notice_supplement evaluation.dependencies.verify_postgres_inventory evaluation.dependencies.verify_native_inventory
uv @uv -m coverage report --include='*postgres_inventory.py,*native_inventory.py,*notice_supplement.py' --fail-under=100
$files = @('evaluation/dependencies/notice_supplement.py','evaluation/dependencies/verify_notice_supplement.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg-native35-mypy" --explicit-package-bases --check-untyped-defs --follow-imports=silent @files
@'
from evaluation.dependencies.notice_supplement import build
from pathlib import Path
import os,hashlib
base=Path(os.environ['RG_QUALIFICATION'])
data=build(base)
target=base/'native-35/source-review.zip'
print(hashlib.sha256(data).hexdigest(),len(data))
if target.exists():assert data==target.read_bytes()
else:target.write_bytes(data)
'@ | uv @uv -
~~~

## Verification and limits

The initial ZIP check found no yyjson header entry. Type checking exposed two possible missing streams. A directory in place of a notice reproduced an AttributeError before the regular-file guard. The [tests](../../../../evaluation/dependencies/verify_notice_supplement.py) now reject that input, altered manifests, altered crates and changed or truncated upstream files. They compare all paths and hashes, repeated builds and the fixed ZIP digest. All 17 combined tests passed with 451 statements and 132 branches covered, zero misses. Ruff 0.17.7, formatting and mypy 1.18.2 passed for both new modules.

Independent Codex review checked all saved ZIP members, CRCs, Git blob identities for the three upstream files and the header bytes. Review prompted a fixed ZIP digest regression. Rebuilding after the regular-file guard reproduced the saved bytes.

Source notices cannot establish which objects were linked into the shipped wheels. Require exact build records for vendored components and reconcile the installer file list, required corresponding sources and attribution before distribution. Retain the [open advisory dispositions](../native-34/REPORT.md#advisory-and-acceptance-limits). No host package, production dependency, security control or acceptance gate changed.
