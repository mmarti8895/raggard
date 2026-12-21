# Contracts image source and pip comparison

RG-P0-ASSETS-49D.1, December 20, 2026. Partial 2.5 under CORE-009, CORE-011, CORE-012 and HUB-024. Inputs are the [pinned configuration](../distribution/registry/py.config.json) and [49E ledger](members.md).

The CPython 3.12.10 XZ archive matches the recipe and the [release manager's key](https://www.python.org/downloads/metadata/pgp/). SHA-256 values for the detached signature and retrieved public key are `2b43538580092e0f3e9b282ccc46773783bc315cc5c4cb7297bf2365fe42d1f3` and `33c3af79f23a83c2a8a569bfd546601be400cb26dd7eb31f6d5e5b621667c391`. The source LICENSE matches installed LICENSE.txt. All 728 overlapping Lib paths match. This comparison covers only shared paths. Compiled module provenance and reproducible build inputs remain open.

The embedded pip 25.0.1 wheel has SHA-256 `c46efd13b6aa8279f33f2864459c8ce587ea6a1a59ee20de055868d8f7688f7f` in both the source and the image. Of 438 files, 437 match installed bytes and the installation RECORD differs. Preserve both separately. The wheel's pip/_vendor/vendor.txt identifies 18 vendored distributions.

**Hold the candidate.** The pip copy of Requests 2.32.3 is within the affected range for [CVE-2024-47081](https://github.com/advisories/GHSA-9hjg-9r4m-mvj7). The version and sessions files match the [upstream wheel](https://pypi.org/pypi/requests/2.32.3/json). The utilities file differs but the credential lookup function matches. No credential, network behavior or runtime reachability was tested. The finding concerns this image, separate from the development lock. Require a reviewed replacement or vendor resolution, a refreshed inventory and regression checks before acceptance. Preserve the other vendored components for separate disposition.

## Source check

Use an unprivileged Ubuntu shell in the private layers-49e cache. Use a temporary keyring. Reject a failed gpgv command or a different primary fingerprint.

~~~sh
set -euo pipefail
umask 077
export GNUPGHOME=$(mktemp -d /tmp/rg-pycheck.XXXXXXXX)
for file in Python-3.12.10.tar.xz Python-3.12.10.tar.xz.asc; do
 if [ ! -f "$file" ]; then curl --silent --show-error --fail --max-time 28 --max-filesize 22000000 "https://www.python.org/ftp/python/3.12.10/$file" -o "$file"; fi
done
echo '07ab697474595e06f06647417d3c7fa97ded07afc1a7e4454c5639919b46eaea  Python-3.12.10.tar.xz' | sha256sum -c -
if [ ! -f python.asc ]; then curl --silent --show-error --fail --max-time 12 --max-filesize 128000 https://github.com/Yhg1s.gpg -o python.asc; fi
gpg --batch --dearmor < python.asc > "$GNUPGHOME/pub.gpg"
gpgv --keyring "$GNUPGHOME/pub.gpg" --status-fd 1 Python-3.12.10.tar.xz.asc Python-3.12.10.tar.xz 2>/dev/null | grep -F VALIDSIG | grep -F 7169605F62C751356D054A26A821E680E5FA6305
sha256sum python.asc Python-3.12.10.tar.xz.asc
~~~

For the Requests comparison acquire requests-2.32.3-py3-none-any.whl from the PyPI release JSON linked above. The check used the exact filename, files.pythonhosted.org over HTTPS, a 12-second timeout and a 128,000-byte ceiling. Preserve the digest below. No package was installed or executed.

~~~powershell
$env:RG_QUALIFICATION="$env:LOCALAPPDATA/Raggard/qualification"
@'
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import io, json, os, tarfile
base = Path(os.environ["RG_QUALIFICATION"]) / "layers-49e"
raw = (base/"contracts.json").read_bytes()
assert sha256(raw).hexdigest() == "460035f34e7cae9d3b3a4e96d89ddfe1e14286a54795ce990aa3a98c66b4c08a"
files = {x['path']:x['sha256'] for x in json.loads(raw) if x['current'] and x['kind']=='file'}
xz = (base/"Python-3.12.10.tar.xz").read_bytes()
assert sha256(xz).hexdigest()=="07ab697474595e06f06647417d3c7fa97ded07afc1a7e4454c5639919b46eaea"
prefix = 'usr/local/lib/python3.12/'
with tarfile.open(fileobj=io.BytesIO(xz),mode="r:xz") as tar:
    def source(path):
        return tar.extractfile("Python-3.12.10/"+path).read()
    assert sha256(source("LICENSE")).hexdigest()==files[prefix+"LICENSE.txt"]
    pip = 'ensurepip/_bundled/pip-25.0.1-py3-none-any.whl'
    blob = source("Lib/"+pip)
    assert sha256(blob).hexdigest()==files[prefix+pip]
    print("pip",len(blob),sha256(blob).hexdigest())
    lib = {m.name.removeprefix('Python-3.12.10/Lib/'):sha256(tar.extractfile(m).read()).hexdigest() for m in tar if m.isfile() and m.name.startswith("Python-3.12.10/Lib/")}
    hits=[n for n in lib if prefix+n in files]
    assert len(hits)==728 and all(lib[n]==files[prefix+n] for n in hits)
with ZipFile(io.BytesIO(blob)) as z:
    matches, differences = [], []
    for item in z.infolist():
        name=prefix+"site-packages/"+item.filename
        if not item.is_dir():
            (matches if files.get(name)==sha256(z.read(item)).hexdigest() else differences).append(item.filename)
    print(len(matches), len(differences), differences[:5])
    assert len(matches)==437 and differences==["pip-25.0.1.dist-info/RECORD"]
    assert b"requests==2.32.3" in z.read("pip/_vendor/vendor.txt")
target=base/"requests-2.32.3-py3-none-any.whl"
assert sha256(target.read_bytes()).hexdigest()=="70761cfe03c773ceb22aa2f671b4757976145175cdfca038c02654d061d6dcc6"
with ZipFile(target) as upstream, ZipFile(io.BytesIO(blob)) as bundled:
    for name in ("requests/__version__.py","requests/sessions.py"):
        assert upstream.read(name)==bundled.read("pip/_vendor/"+name)
    def part(s): return s.split(b'def get_netrc_auth(')[1].split(b'\ndef ')[0]
    assert part(upstream.read("requests/utils.py"))==part(bundled.read("pip/_vendor/requests/utils.py"))
'@ | .venv/Scripts/python.exe -I -B -
if ($LASTEXITCODE) { throw 'Source mismatch' }
~~~
