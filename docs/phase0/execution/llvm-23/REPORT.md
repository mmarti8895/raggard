# RG-P0-LLVM-23 • Optional PostgreSQL JIT inputs

On 2026-12-17 the lead checked the LLVM row of the [asset matrix](../openspec-apply-01/asset-matrix/REPORT.md) for OpenSpec rg-p0-deps 2.4 after 1.1 and 2.1. This supports CORE-009, CORE-011, CORE-012 and HUB-024 at base `0a32b7b155c341d262d4020c0c76cbd42f291815`. Scope is static package identity and notice inventory. The lead owns this report and the backlog, status and traceability entries. No packages were installed or executed.

## Findings

Both archives in the [server receipt](../postgres-cve-22/disposition.json) matched their SHA-256 pins. The optional member `usr/lib/postgresql/16/lib/llvmjit.so` has different dependencies despite identical size (125,192 bytes).

| Server | Module SHA-256 | LLVM DT_NEEDED |
| --- | --- | --- |
| Ubuntu 16.15, rejected | `1dcb5ddd490add26e03af18f3855300ace91a8cf1466409d3120824d9d734aa9` | libLLVM-17.so.1 |
| PGDG 16.16, evaluation only | `4b901f61cf9ebf575552b707f615e351910a7f1e862e5a2d085a8de1d6544cdc` | libLLVM.so.19.1 |

The [historical loader inventory](../resume-05/native/run-03/inventory.json) found no candidate for LLVM 17. The PGDG module matches the [installed-file receipt](../postgres-local-01/installed-files.json). The [host query](../postgres-local-01/packaging-limits.json) reported libllvm19 version `1:19.1.1-1ubuntu1~24.04.2` despite failing for two unrelated management packages. The signed Noble security index contains an amd64 build at this version from llvm-toolchain-19. The [archive](https://snapshot.ubuntu.com/ubuntu/20261205T000000Z/pool/main/l/llvm-toolchain-19/libllvm19_19.1.1-1ubuntu1~24.04.2_amd64.deb) matched that record.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| llvm19.deb | 28737618 | `a62f1074eb7aecf10e00fed9c7c967dc6c801fae444a40b8007e246320f5ee15` |
| usr/lib/x86_64-linux-gnu/libLLVM.so.19.1 | 128938904 | `7e016cffd3eb077fa338b8ec08a7ab500e43c7460223d4b1f5c6b1bf10274b24` |
| usr/share/doc/libllvm19/copyright | 6967 | `4c22cf66ddd6dfae2ac4e034342f93a9c96581d5e88c7bb700a125a71cf66cd7` |

The library SONAME matches the PGDG module request. This comparison cannot identify installed library bytes or prove loading. JIT stays off. The copyright file names APACHE-2-LLVM-EXCEPTIONS and references /usr/share/common-licenses/Apache-2.0 outside this package. It also lists MIT, BSD, Python and solar-public-domain entries for specific source paths. Their inclusion in the compiled library needs separate review.

**Task 2.4 remains open.** The native reviewer still needs exact host bytes, applicable notices including external texts, component mapping and advisory dispositions for selected builds. LLVM 19 cannot fill the historical LLVM 17 gap. Other matrix rows and Linux runtime checks remain separate.

## Verification

Reused the [signed snapshot inputs](../postgres-cve-22/REPORT.md). Git for Windows gpgv verified fingerprint `F6ECB3762474EDA9D21B7022871920D1991BC93C`. The 1,263,896-byte Packages.xz matched the signed main/binary-amd64 SHA-256 `3ba8cac611d32f26fcc3eb14a9fe6b223b0eb56c8e235fc5c8b9c063d20efcce`. The first curl attempt failed during Windows TLS setup. The approved retry succeeded. An independent native Codex reviewer reproduced the signature, version, archive identity, library and copyright hashes, external text gap and ELF distinction. This was technical review only.

Strict OpenSpec validation, six local links and the four member hashes below passed. Direct verify_planning.py failed on Windows default encoding and then CRLF snapshot hashes under UTF-8. The repository's LF-normalizing `python -I -B scripts/sandbox.py` passed on approved retry after a nested Windows token error (170 requirements, 42 tasks, eight negative controls).

From the temporary input directory with the five receipt inputs and llvm19.deb, reproduce with PowerShell, Git for Windows and Python 3.10.11. Compare hashes before inspecting members.

```powershell
& 'C:\Program Files\Git\usr\bin\gpgv.exe' --status-fd 1 --keyring ./ubuntu.gpg InRelease
Get-FileHash Packages.xz,InRelease,fixed.deb,server.deb,llvm19.deb
Select-String ' main/binary-amd64/Packages.xz$' InRelease
python -I -B -c "import lzma;print(next(x for x in lzma.open('Packages.xz','rt').read().split('\n\n') if x.startswith('Package: libllvm19\n')))"
@'
from subprocess import check_output
import hashlib,struct
def data(pkg):
 name=next(x for x in check_output(['tar.exe','-tf',pkg]).decode().splitlines() if x.startswith('data.tar'))
 return check_output(['tar.exe','-xOf',pkg,name])
def read(b,path):return check_output(['tar.exe','-xOf','-',path],input=b)
print(check_output(['tar.exe','-tvf','-'],input=data('llvm19.deb')).decode())
for pkg,path in [('server.deb','./usr/lib/postgresql/16/lib/llvmjit.so'),('fixed.deb','./usr/lib/postgresql/16/lib/llvmjit.so'),('llvm19.deb','./usr/lib/x86_64-linux-gnu/libLLVM.so.19.1'),('llvm19.deb','./usr/share/doc/libllvm19/copyright')]:
 b=read(data(pkg),path)
 print(pkg,path,len(b),hashlib.sha256(b).hexdigest())
 if 'copyright' in path:
  print(b.decode()[:900]);print([l for l in b.decode().splitlines() if 'License' in l or 'Files:' in l]);continue
 assert b[:6]==b'\x7fELF\x02\x01'
 off=struct.unpack_from('<Q',b,40)[0]
 size,num=struct.unpack_from('<HH',b,58)
 secs=[struct.unpack_from('<IIQQQQIIQQ',b,off+i*size) for i in range(num)]
 dyn,=[s for s in secs if s[1]==6]
 strings=secs[dyn[6]][4]
 for tag,index in struct.iter_unpack('<QQ',b[dyn[4]:dyn[4]+dyn[5]]):
  if tag in (1,14): print(tag,b[strings+index:b.index(0,strings+index)].decode())
'@ | python -I -B -
```
