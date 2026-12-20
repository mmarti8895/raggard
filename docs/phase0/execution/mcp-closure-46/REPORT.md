# MCP wheels in the active profile

RG-P0-MCP-CLOSURE-46, December 20, 2026, base 4b42ec4. Partial [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence after 1.1 for CORE-009, CORE-011, CORE-012 and HUB-024.

## What the archives establish

The [offline check](../../../../evaluation/dependencies/test_mcp_closure.py) first verifies the 60 active pins against the [Native-33 inventory](../native-33/python.cdx.json). Starting at MCP 2.3.0, the dependency graph reaches 28 packages including MCP itself. All 28 [archived wheels](wheels.json) matched the selected filenames and SHA-256 values. The files total 9,945,760 bytes. Each digest appears under the corresponding name and version in [mcp.lock](../../dependency-results/resolution/mcp.lock).

The [historical audience receipt](../../dependency-results/mcp-tests/evidence.json) records the same 28 package versions after normalization of distribution names. It identifies the exact SDK wheel by filename and hash. The other 27 installed versions have no individual wheel digest in that receipt. Their current files match the lock, which allows multiple hashes per version. We cannot infer that the original environment used those same 27 files.

The [nine prior cases](../compatibility-04/REPORT.md) still cover only the SDK's audience configuration with synthetic claims. This inspection did not recreate the environment, import candidates, repeat the cases or contact a service. A selected ingress and verifier, issuer and signature checks, scoped authorization, session isolation, revocation and audit evidence remain open. Keep task 3.4 pending.

## Verify offline

From the project root in PowerShell, compare the retained archive with the recorded digests. This uses the original local archive. No installation is needed.

~~~powershell
@'
from pathlib import Path
from hashlib import sha256
import os, re, json
base = Path("docs/phase0")
lock = (base / "dependency-results/resolution/mcp.lock").read_text(encoding="utf-8")
packages = set(re.findall(r"^([\w-]+)==", lock, re.M))
archive = Path(os.environ["LOCALAPPDATA"]) / "Raggard/qualification/native-33/rg-inventory32"
matches = sorted(p for p in archive.glob("*.whl") if p.name.split("-")[0].lower().replace("_", "-") in packages)
assert len(matches) == len(packages) == 28
digests = {p.name: sha256(p.read_bytes()).hexdigest() for p in matches}
receipt = base / "execution/mcp-closure-46/wheels.json"
assert digests == json.loads(receipt.read_bytes())
print(len(matches), sum(p.stat().st_size for p in matches))
'@ | python -I -B -S -
~~~

Run the regression with the offline tool cache. It reads the saved archive receipt and checks the LF-normalized lock and historical receipt against the [Compatibility-04 input hashes](../compatibility-04/input-hashes.json).

~~~powershell
$files=@('evaluation/dependencies/test_mcp_closure.py')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg46.coverage'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_verified_profile evaluation.dependencies.postgres_controls.test_checkpoint_profile
uvx --offline coverage report --include='*test_mcp_closure.py' -m --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg46-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

The first five cases failed against an empty comparison, with zero wheels returned instead of 28 and no rejection of changed inputs. A later duplicated-lock case failed because the dictionary silently replaced a prior entry. Explicit rejection fixed it. Swapping two hashes between packages also fails even though both hashes still occur in the file. All 15 tests passed. The new module covered 87 statements and 28 branches with zero misses. Ruff lint, formatting and mypy passed.
