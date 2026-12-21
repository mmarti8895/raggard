# Node.js 24.14.0 Linux x64 in Nexus layer 3

RG-P0-ASSETS-49D.2, 20 December 2026, base 3f8665a. Partial [task 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024. This follows the [Compose inventory](REPORT.md) and [layer verification](../layers/REPORT.md).

## Release and delivered files

GnuPG gpgv 2.4.4 verified the [retained signed checksums](node-sums.asc) from the [Node.js release](https://nodejs.org/dist/v24.14.0/SHASUMS256.txt.asc) with the [official active keyring](https://github.com/nodejs/release-keys/tree/aa9c60e03ede6da1e133786ee621a6083b3a5e71/gpg-only-active-keys). The single valid signer was `108F52B48DB57BB0CC439B2997B01419BD92F80A`, also listed in the [pinned image recipe](../distribution/registry/node.config.json). The retained Linux archive matched the signed SHA-256. The older local file named `signature` contained a different signer's status output. This check used the Node.js signed message.

Every regular file under `usr/local/` in Nexus layer 3 matched the release at its corresponding path. The 2,291 matches account for 139,668,306 bytes. All three release symlinks retained their targets. The image added `bin/nodejs` pointing to `/usr/local/bin/node`. The only omissions were 2,268 regular files in OpenSSL architecture directories other than `linux-x86_64`, as specified by the recipe.

| Relative file | SHA-256 |
|---|---|
| bin/node | `e237a2839d0cbdc9a9a2adda1a184afc0f5b20306ffbe923af5686550472d8a8` |
| LICENSE | `4573185d56580da2b890ba34a85a409257640f1c5632eade4300137266194d18` |
| lib/node_modules/npm/LICENSE (11.9.0) | `7610d223851f421d315df5e77974f1c68a04b97e02060e5bbbcf13d95e3ca257` |
| lib/node_modules/corepack/LICENSE.md (0.34.6) | `30a7b8ba5c4483d97d6123f5634da2362d578fb81f42ed6e1dfbb84fb1cd8fe4` |

The same signature covers the source and Windows executable digests recorded in [Assets-49B](../assets-49b/host.json). The Linux LICENSE hash matches that source record. Keep 2.5 open. This checks Node.js release identity and layer contents. Image publisher authentication, other layers, permissions, reproducible compilation, complete vendored inventory, license and advisory review and runtime behavior remain separate.

## Replay

Run in PowerShell 7 from the checkout root. Use the retained layer and [Linux release archive](https://nodejs.org/dist/v24.14.0/node-v24.14.0-linux-x64.tar.xz) at the paths below. The WSL temporary path may need replacement. The only GET in this replay retrieves the pinned public keyring. gpgv reads the keyring from an anonymous memory file. No key import, image execution or archive extraction is required.

~~~powershell
@'
import gzip, io, json, lzma, os, subprocess, tarfile, urllib.request
from pathlib import Path
from hashlib import sha256

docs = Path("docs/phase0/execution/image-inventory")
wsl = ["wsl.exe","-d","Ubuntu-24.04","-u","raggard","--exec","/usr/bin/timeout","20"]
def fetch(url, digest):
    with urllib.request.urlopen(url, timeout=15) as response:
        assert response.url == url
        data = response.read(32769)
    assert len(data) <= 32768 and sha256(data).hexdigest() == digest
    return data

keys = fetch("https://raw.githubusercontent.com/nodejs/release-keys/"
             "aa9c60e03ede6da1e133786ee621a6083b3a5e71/gpg-only-active-keys/pubring.kbx",
             "1a27df3b391ebb75841536d27cc649c2baca2b8ad6588eb035b42e492c7bfab7")
sums = (docs / "node-sums.asc").read_bytes().replace(b"\r\n", b"\n")
assert sha256(sums).hexdigest() == "a09248bb9e1000b7adf27c1a51e2288477b98c2eb04e3907b061d0203eaf6cb5"
check = """
import os, subprocess, sys
fd = os.memfd_create('node.kbx')
assert os.write(fd, sys.stdin.buffer.read(18974)) == 18974
os.lseek(fd, 0, os.SEEK_SET)
ret = subprocess.run(['/usr/bin/gpgv', '--homedir', '/nonexistent', '--keyring',
                      '/proc/self/fd/'+str(fd), '--status-fd', '2', '--output', '-', '-'],
                     pass_fds=(fd,), input=sys.stdin.buffer.read(3850), timeout=10)
sys.exit(ret.returncode)
"""
result = subprocess.run(wsl + ["/usr/bin/python3", "-I", "-B", "-c", check],
                        input=keys+sums, capture_output=True, timeout=25)
signer = b"108F52B48DB57BB0CC439B2997B01419BD92F80A"
valid = [line.split()[2] for line in result.stderr.splitlines() if line.startswith(b"[GNUPG:] VALIDSIG ")]
assert result.returncode == 0 and valid == [signer]
assert signer in (docs.parent / "distribution/registry/node.config.json").read_bytes()
signed = result.stdout.decode("ascii").splitlines()

name = "node-v24.14.0-linux-x64"
archive = subprocess.run(wsl + ["/usr/bin/head", "-c", "31039305",
                         "/tmp/raggard-cli.DhnolMay/" + name + ".tar.xz"],
                         capture_output=True, timeout=25, check=True).stdout
digest = sha256(archive).hexdigest()
assert len(archive) == 31039304 and digest == "41cd79bb7877c81605a9e68ec4c91547774f46a40c67a17e34d7179ef11729df"
assert f"{digest}  {name}.tar.xz" in signed
layer = Path(os.environ["LOCALAPPDATA"]) / "Raggard/qualification/layers-49e/nexus-3.tgz"
with layer.open("rb") as f:
    blob = f.read(49249490)
assert len(blob) == 49249489 and sha256(blob).hexdigest() == "a57bdd3e230f749f2933290b5dc58aec8a1c451658b915deaabc080db7eb6631"
with gzip.GzipFile(fileobj=io.BytesIO(blob)) as f:
    raw = f.read(143538177)
assert len(raw) == 143538176 and sha256(raw).hexdigest() == "7a0c9255fc5c4e74a09a0b0aa5025470a81f3059dd03fa53f0fcd712429d2947"
with lzma.LZMAFile(io.BytesIO(archive)) as f:
    release = f.read(256 * 1024**2 + 1)


assert len(release) == 197969920 and sha256(release).hexdigest() == "400dd0f7fa40d8c9816cefd8288d789bb538b977cc7e864ff3f11b0d38388d81"

def files(data, prefix):
    members = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tar:
        for m in tar:
            if not m.name.startswith(prefix) or m.isdir():
                continue
            key = m.name[len(prefix):]
            assert key not in members
            if m.issym():
                members[key] = m.linkname
            else:
                assert m.isfile() and not m.sparse and 0 <= m.offset_data <= len(data) - m.size
                members[key] = data[m.offset_data:m.offset_data+m.size]
    return members

original = files(release, name + "/")
actual = files(raw, "usr/local/")
assert len(original) == 4562 and len(actual) == 2295
assert actual.pop("bin/nodejs") == "/usr/local/bin/node"
arch = "include/node/openssl/archs/"
excluded = {k for k in original if k.startswith(arch) and not k.startswith(arch+"linux-x86_64/")}
assert len(excluded) == 2268 and all(isinstance(original[k], bytes) for k in excluded)
assert actual == {k: v for k, v in original.items() if k not in excluded}
assert sum(isinstance(v, str) for v in actual.values()) == 3
host = json.loads((docs.parent / "assets-49b/host.json").read_bytes())["node"]
assert host["binary"] + "  win-x64/node.exe" in signed
assert host["source"] + "  node-v24.14.0.tar.xz" in signed
assert sha256(actual["LICENSE"]).hexdigest() == host["license"]
print(sum(len(v) for v in actual.values() if isinstance(v, bytes)))
for package in ("npm", "corepack"):
    print(package, json.loads(actual[f"lib/node_modules/{package}/package.json"])["version"])
for path in ("bin/node","LICENSE","lib/node_modules/npm/LICENSE","lib/node_modules/corepack/LICENSE.md"):
    print(path, sha256(actual[path]).hexdigest())
'@ | python3.12.exe -I -B -
if ($LASTEXITCODE) { throw 'Node.js release comparison failed' }
openspec.cmd validate rg-p0-deps --strict
~~~

Python 3.12.10 replayed the comparison. Changing one signed checksum byte after the receipt check caused gpgv to reject the message. Changing one in-memory executable byte after layer verification failed the member comparison. Strict OpenSpec validation passed.
