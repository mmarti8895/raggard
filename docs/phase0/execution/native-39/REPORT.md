# Native build evidence and Ubuntu update check

December 21, 2026. RG-P0-DEPS 2.4 after 1.1 and 2.1, CORE-009, CORE-011, CORE-012 and HUB-024. This extends [Native-37](../native-37/REPORT.md) and [Native-38](../native-38/REPORT.md). No installation, execution of archive contents or distribution. Retain the source correspondence and signature checks separately.

## Which build outputs match

The [17 ZIPs](artifacts.tsv) came from public upstream Actions runs. Each row identifies a repository, run, artifact ID, byte count and archive SHA-256. The review compared each selected member to its original private cache bytes and [publication digest](../native-37/publication.json). It found **eight exact wheel and source pairs**. Publisher signatures cover six of these pairs in Native-37. The other two, PyYAML and pydantic-core, have matching bytes but no verified publication signature in those records.

| Package | Run or job | Result |
|---|---|---|
| charset-normalizer | [build](https://github.com/jawah/charset_normalizer/actions/runs/45091865280) | Both matched |
| cryptography | [build](https://github.com/pyca/cryptography/actions/runs/47263158948/job/144809791330), [publish](https://github.com/pyca/cryptography/actions/runs/47264241403/job/144810861560) | Both matched, including the selected cp311 abi3 wheel |
| pydantic-core | [wheel](https://github.com/pydantic/pydantic/actions/runs/44523393575/job/135557549355), [source](https://github.com/pydantic/pydantic/actions/runs/44523393575/job/135557548232) | Both matched at Pydantic revision 1642a816171707dd8c58da6fff8061a59348402c |
| PyYAML | [wheel](https://github.com/yaml/pyyaml/actions/runs/44835230221/job/136632781911), [merge](https://github.com/yaml/pyyaml/actions/runs/44835230221/job/136635748832) | Both matched in the merged ZIP. The libyaml cache label 0.2.6 cannot identify its bytes. |
| rpds-py | [build](https://github.com/crate-py/rpds/actions/runs/37216390589) | Both matched |
| uuid-utils | [build](https://github.com/aminalaee/uuid-utils/actions/runs/46062815944) | Both matched |
| websockets | [build](https://github.com/python-websockets/websockets/actions/runs/41066009694) | Both matched |
| xxhash | [build](https://github.com/ifduyue/python-xxhash/actions/runs/42624612610) | Both matched |
| zstandard | [wheel](https://github.com/indygreg/python-zstandard/actions/runs/47389729649/job/145239542310), [source](https://github.com/indygreg/python-zstandard/actions/runs/47389730060/job/145239539437) | Both failed exact identity. Do not substitute either archive. |
| cffi | [release job](https://github.com/python-cffi/cffi/actions/runs/30836879169/job/91764159393) | Logs returned HTTP 410. No retained build ZIP listed. |
| orjson | [publisher run](https://github.com/ijl/orjson/actions/runs/37631788047) | Jobs and artifacts returned HTTP 404. Cause unknown. |
| ormsgpack | [wheel](https://github.com/ormsgpack/ormsgpack/actions/runs/42514887867/job/128835626722) | Job reported artifact 13630668905. No downloadable ZIP listed. |

The zstandard wheel contains 11 regular files and the source contains 104. Their names and content digests match the pins. ZIP entry times differ. TAR modification times and header checksums differ. The two builds at bcb8355ec313b7c2653a9eb033572d27e33c06a3 do not prove which process published the retained archives. Preserve the mismatches and require supplier confirmation.

### Cryptography 51.0.1

The publisher's recorded revision is 7004813b5d1f573103c5357128c6443fbf49e861 on main. Its run downloaded the two listed ZIPs from the separate [tag build](https://github.com/pyca/cryptography/actions/runs/47263158948) at 0221b028c126b682abadbc37f56f6ca2a2a453f3. Both archive digests appear in the publisher log. The wheel job logged the same input source ZIP hash, cp311 abi3 build, OpenSSL SBOM argument and output wheel ZIP hash. The wheel contains the [previously reviewed SBOMs](../native-33/crypto/receipt.json). Reuse the OpenSSL 4.1.1 source and notice correspondence independently of Ubuntu's system library.

The logged builder pulls identify these manifests. These observations do not authenticate base layers, cache contents, compiler inputs or final linkage. The upstream logs are unsigned. The runs supply build evidence beyond the PyPI publication predicates, with no reproducible build or license approval implied.

| Job | Image | Observed SHA-256 |
|---|---|---|
| cryptography | ghcr.io/pyca/cryptography-manylinux_2_34:x86_64 | `1cee5ff405c92fad10af58e20c2316470dead0b658c7c0a581d696590ce62cff` |
| PyYAML | quay.io/pypa/manylinux_2_28_x86_64 | `e0adf18521ad35192df733a6c62d35df7801957d24e0470238aacecfab2188a3` |
| pydantic-core | quay.io/pypa/manylinux2014_x86_64 | `e6a785657009c612fe2a85fa933051d03a50ba62b1c5e47d62abcab546a2e423` |
| zstandard, differing build | quay.io/pypa/manylinux2014_x86_64 | `8519110f0fe4b92533ca2a75f9207491ca15cca74a26937de3e21897d9f5f7ab` |

## Ubuntu

The independent review checked Launchpad's primary archive for published Noble amd64 binaries in Security and Updates. Versions of [libc6](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/255554394), [libicu74](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/255418558), [libpam0g](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/248863268), [libuuid1](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/254866032), [libxml2](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/251112986) and [libssl3t64](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/254897943) matched [Native-36](../native-36/REPORT.md). The 21 previously reviewed source rows still show 12 deferred, four ignored, four unaffected and one in progress. This metadata check does not replace signed archive validation.

[Ubuntu's libxml2 tracker](https://ubuntu.com/security/CVE-2026-137073) retains the deferred fix. [Ubuntu's OpenSSL tracker](https://ubuntu.com/security/CVE-2026-120666) lists work in progress in 3.0.13-0ubuntu3.19~surge1. Keep 3.0.13-0ubuntu3.18 under review. [Proposed .19](https://api.launchpad.net/1.0/ubuntu/+archive/primary/+binarypub/255687316) has a [different changelog entry](https://changelogs.ubuntu.com/changelogs/pool/main/o/openssl/openssl_3.0.13-0ubuntu3.19/changelog). No fixed replacement was selected. Preserve optional exclusions, the old PostgreSQL rejection and the separate Pop record.

Independent review matched all 17 public artifact records to the repository, run, ID, byte count and digest in the table. The private ZIPs total 95,747,811 bytes. Review confirmed the eight exact pairs and the two differing archives. The latter contain 14 wheel entries including three directories and 114 source entries including ten directories. All file contents matched. Timestamps differ across both sets of entries. The signed publisher run equals the recorded artifact run for charset-normalizer, rpds-py, uuid-utils, websockets and xxhash only.

## Offline replay

Use Windows Python 3.12.10, the Native-33 cache and the private qualification directory. For each row retain the upstream Actions artifact as native-39/ARTIFACT.zip. Download only through the upstream repository's artifact interface while available. Verify the listed byte ceiling and digest before reading members. Never export access URLs or unpack an archive. Run from the project root without optimization.

~~~powershell
@'
import hashlib, io, json, os, tarfile, zipfile
from pathlib import Path
root = Path("docs/phase0/execution")
cache = Path(os.environ["LOCALAPPDATA"])/"Raggard/qualification"
pins = (root/"native-37/publication.json").read_bytes().replace(b"\r\n",b"\n")
assert hashlib.sha256(pins).hexdigest()=="d9b3c68a63e7349da090f9f5bbf1dd9d278027809f13ad2eed8b68d4eef8afe7"
pub = json.loads(pins)
different = {
    "wheel": "042c199059beec1fa2a634818dea4121f7e2be839554599191e4ba17da28996a",
    "sdist": "a620ca8a1e5a7d1cf593a642979ebb0cb592bf4f2123969a8a02770de37579f2",
}
def files(data,k):
    if k=="sdist":
        with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as t:
            assert len(t.getmembers())==114 and sum(i.size for i in t)<30000000
            return {i.name:hashlib.sha256(t.extractfile(i).read()).hexdigest() for i in t if i.isfile()}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert len(z.infolist())==14 and sum(i.file_size for i in z.infolist())<30000000
        return {i.filename:hashlib.sha256(z.read(i)).hexdigest() for i in z.infolist() if not i.is_dir()}

found = set()
rows = (root/"native-39/artifacts.tsv").read_text().splitlines()[1:]
for row in rows:
    name,repo,run,uid,size,digest = row.split("\t")
    archive = cache/"native-39"/(uid+".zip")
    assert 0 < archive.stat().st_size == int(size) <= 40000000
    with archive.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
        with zipfile.ZipFile(stream) as z:
            matches = 0
            for kind, folder in (("wheel","rg-inventory32"),("sdist","rg-native33-sources")):
                filename = pub[name][kind]
                hits = [i for i in z.infolist() if Path(i.filename).name==filename]
                if not hits:
                    continue
                item, = hits
                assert item.file_size < 8000000
                data = z.read(item)
                local = filename if kind=="wheel" else name+".tar.gz"
                retained = (cache/"native-33"/folder/local).read_bytes()
                assert hashlib.sha256(retained).hexdigest()==pub[name][kind+"_sha256"]
                if name=="zstandard":
                    assert hashlib.sha256(data).hexdigest()==different[kind] and data!=retained
                    assert files(data,kind)==files(retained,kind)
                else:
                    assert retained==data
                assert (name,kind) not in found
                found.add((name,kind))
                matches += 1
            assert matches
assert len(rows)==17 and len(found)==18
assert all((name,"wheel") in found and (name,"sdist") in found for name,_ in found)
print(len(rows),len(found),sorted(set(pub)-{name for name,_ in found}))
'@ | .venv/Scripts/python.exe -I -B -
if ($LASTEXITCODE) { throw 'Artifact correspondence changed' }
~~~

Expect 17 ZIPs, 18 members including both recorded mismatches and three packages without ZIP evidence. Complete 2.4 only after exact build and binary decisions, final delivery manifest, source distribution plan and independent notice review.
