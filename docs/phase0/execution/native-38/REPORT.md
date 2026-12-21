# Ubuntu common texts and advisory review

RG-P0-DEPS-NATIVE-38, December 20, 2026. Partial 2.4 under CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1 and 2.1. Compare all common texts used by [Native-34](../native-34/notices.json) with the signed Ubuntu package index. Preserve the old review ZIP and [separate supplement](../native-35/REPORT.md).

The initial [test](../../../../evaluation/dependencies/verify_common_notices.py) found `common-licenses/MPL-1.1` missing. The libffi8 copyright references three texts in one brace expression. Expanding it supplied the missing text. The new review copy has all 15 referenced texts including GFDL, GPL and LGPL aliases, plus the original wheel and package notices. All 130 original contents match. MPL-1.1 has SHA-256 `f849fc26a7a99981611a3a370e83078deb617d12a45776d6c4cada4d338be469`.

## Advisory disposition

The [historical comparison](../native-33/advisory/source-comparison.json) lacked direct confirmation for CVE-2026-137073. On December 20 [Ubuntu's libxml2 record](https://ubuntu.com/security/CVE-2026-137073) lists Noble as vulnerable with a deferred fix. Keep 2.9.14+dfsg-1.3ubuntu3.10 pending binary review. [Ubuntu OpenSSL](https://ubuntu.com/security/CVE-2026-120666) still lists work in progress. Keep .18 separate from the proposed .19 and from the wheel's embedded library. Preserve the other source dispositions, optional module exclusions, host isolation and historical Pop record.

## Acquisition

Use the [Native-36 authenticated indexes](../native-36/sources.json), September 8 Noble updates amd64 Packages SHA-256 `5056d00235b3f08ab58e6417f47515b4f99e64310fbb905c7024348e97c13a4b`. The 73,220-byte base-files package supplies comparison texts only. Run once in PowerShell with a fresh directory and unprivileged WSL. Skip acquisition when replaying saved inputs.

~~~powershell
$env:RG_QUALIFICATION = "$env:LOCALAPPDATA/Raggard/qualification"
$out = "$env:RG_QUALIFICATION/native-38"
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null
curl.exe --fail --max-filesize 73220 --max-time 18 --silent --show-error 'https://snapshot.ubuntu.com/ubuntu/20260908T000000Z/pool/main/b/base-files/base-files_13ubuntu10.5_amd64.deb' -o "$out/base-files_13ubuntu10.5_amd64.deb"
if ($LASTEXITCODE) { throw 'Download failed' }
@'
from pathlib import Path
import hashlib, os, subprocess
base = Path(os.environ["RG_QUALIFICATION"]) / "native-38"
data = (base / "base-files_13ubuntu10.5_amd64.deb").read_bytes()
if hashlib.sha256(data).hexdigest() != "87e8c41e62f61625fb78a982d0bc0a70f40ef8375bc313b154914d1b3759c823":
    raise ValueError("base-files digest")
payload = subprocess.run(["wsl.exe", "-d", "Ubuntu-24.04", "-u", "raggard", "--",
                          "dpkg-deb", "--fsys-tarfile", "-"], input=data,
                         stdout=subprocess.PIPE, check=True, timeout=10).stdout
with (base / "base-files.tar").open("xb") as target:
    target.write(payload)
'@ | .venv/Scripts/python.exe -I -B -
if ($LASTEXITCODE) { throw 'Archive mismatch' }
~~~

## Offline replay

~~~powershell
$env:RG_QUALIFICATION = "$env:LOCALAPPDATA/Raggard/qualification"
$env:COVERAGE_FILE = "$env:TEMP/rg-common38.coverage"
$py = '.venv/Scripts/python.exe'
$file = 'evaluation/dependencies/verify_common_notices.py'
& $py -m ruff check $file
& $py -m ruff format --check $file
& $py -m mypy --follow-imports=silent $file
& $py -B -m coverage run --branch -m unittest evaluation.dependencies.verify_common_notices
& $py -m coverage report --include='*verify_common_notices.py' -m --fail-under=100
& $py -B -c "from evaluation.dependencies.verify_common_notices import *; b=build(ORIGINAL,PAYLOAD); print(len(b),digest(b))"
~~~

Python 3.12.10 passed both tests including two substitutions, all 48 statements and 14 branches. Ruff, formatting and mypy passed. Independent Codex review matched the release and index hashes, archive bytes and TAR members, checked the 15 texts and reproduced the private native-38/common-review.zip, 1,309,338 bytes, SHA-256 `a0d4dbf3a92e27dc71a22567469402c1592d8b7449adc6e6470b6de45eb66b65`.

The [build and redistribution review](../native-37/REPORT.md#acceptance) still requires the final file list, vendored input provenance, corresponding sources, notice delivery and binary decisions. No host change, distribution or release.
