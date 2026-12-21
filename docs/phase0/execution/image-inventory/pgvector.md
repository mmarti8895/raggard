# pgvector 0.8.7 source and installed files

RG-P0-ASSETS-49D.7, 20 December 2026, base 3cdaa9b. This extends the [Compose inventory](REPORT.md) for [RG-P0-DEPS 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md) under CORE-009, CORE-011, CORE-012 and HUB-024. Scope is the pinned [postgres image](../distribution/registry/pg.json), layers 15 and 16 only.

## What matched

Layer 15 contains 158 regular files under `tmp/pgvector/`. After removing each archive's enclosing directory, every path and byte matches the [Native-36 source archive](../native-36/sources.json) for pgvector 0.8.7. The source archive's PAX comment is `f37c13f68b57d2c3472b2214fbcff699d6d34876`. This identifies a candidate revision. The comparison covers upstream source files only. It excludes archive metadata and the Ubuntu packaging changes documented in [Native-36](../native-36/REPORT.md).

Layer 16 records the whiteout `tmp/.wh.pgvector`. Account for the 732,172 source bytes in the distributed lower layer even though the directory is hidden in the merged view. Together the two layers cost 1,083,195 compressed bytes or 3,367,936 expanded tar bytes, including unrelated files and archive overhead. The [installed file index](pgvector.tsv) lists all 69 regular files under `usr/` in layer 16, totaling 1,740,626 bytes.

| Installed group | Files | File bytes | Correspondence |
|---|---:|---:|---|
| SQL | 42 | 87,457 | 41 upgrade scripts and `vector--0.8.7.sql` from `sql/vector.sql` |
| Control and headers | 4 | 4,772 | `vector.control` declares 0.8.7. The three headers match `src/`. |
| LICENSE and README.md | 2 | 43,409 | Both files under `usr/share/doc/pgvector/` match the archive root. |
| Shared object | 1 | 1,213,144 | `vector.so` SHA-256 is `d8d218a6420f632e466864501b801194752814be1cacbf69470acf4f952de148`. |
| LLVM bitcode | 20 | 391,844 | 19 modules and `vector.index.bc` |

All 48 files with a source member matched byte for byte. A dash in the index marks the 21 compiled files. Their hashes establish the observed identities only. Keep 2.5 open for build provenance, publisher authentication, source delivery, notice and license review, advisory assessment and runtime checks. No image code ran.

## Offline verification

Use PowerShell 7 from the checkout root with the retained archives. The comparison checks bounded compressed and expanded bytes before parsing any tar member. The [layer records](../layers/observed.json) supply the pinned sizes and digests. The initial check failed on the missing index. Python 3.12.10 then matched the LF-normalized TSV with SHA-256 `2f060da019afcdde0baa9edc961de5d5d81bde055c9df08173bc4a336b83a6a2`. Separate in-memory changes to a source file, installed LICENSE and compiled object each failed an assertion. No files were extracted.

~~~powershell
@'
import gzip, io, json, os, tarfile
from hashlib import sha256
from pathlib import Path


root = Path(os.environ["LOCALAPPDATA"]) / "Raggard/qualification"
docs = Path("docs/phase0/execution")
raw = (docs / "layers/observed.json").read_bytes().replace(b"\r\n", b"\n")
assert sha256(raw).hexdigest() == "716d90f1509324391b0228d4d3e80abc24a4e00f5e1f933e091655a5821987b8"
pins = json.loads(raw)["postgres"]["layers"]

def members(name, size, digest, length, diff):
    with (root / name).open("rb") as f:
        buf = f.read(size + 1)
    assert len(buf) == size and sha256(buf).hexdigest() == digest
    with gzip.GzipFile(fileobj=io.BytesIO(buf)) as f:
        data = f.read(length + 1)
    assert len(data) == length and sha256(data).hexdigest() == diff
    records = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        if name.startswith("native-36/"):
            assert archive.pax_headers["comment"] == "f37c13f68b57d2c3472b2214fbcff699d6d34876"
        for m in archive:
            assert m.isdir() or (m.isfile() and m.sparse is None)
            if m.isfile():
                assert m.name not in records and 0 <= m.offset_data <= len(data) - m.size
                records[m.name] = data[m.offset_data:m.offset_data+m.size]
        print(name, len(records), archive.pax_headers)
    return records

def layer(i):
    p = pins[i-1]
    return members(f"layers-49e/postgres-{i}.tgz", p["bytes"], p["digest"][7:],
                   p["expanded_bytes"], p["diff_id"][7:])

source = members("native-36/pgvector_0.8.7.orig.tar.gz", 133050,
                 "b028949dce65a39818cf2bccd64c0a2abc68262a2079f598b161de9c82c9510e", 870400,
                 "0c657b078f46408a99ea57be089cc17e5c4e0f8e6d10e05a08224d77d5f1ffa0")
added, built = layer(15), layer(16)
def relative(files, prefix):
    assert all(k.startswith(prefix) for k in files)
    return {k[len(prefix):]: v for k, v in files.items()}

tree = relative(source, "pgvector-pgvector-f37c13f/")
assert relative(added, "tmp/pgvector/") == tree and len(tree) == 158
assert built["tmp/.wh.pgvector"] == b""
assert b"default_version = '0.8.7'" in tree["vector.control"]
ext = "usr/share/postgresql/16/extension/"
copied = {ext + "vector.control": "vector.control"}
for name in ("LICENSE", "README.md"):
    copied["usr/share/doc/pgvector/" + name] = name
for name in ("halfvec.h", "sparsevec.h", "vector.h"):
    copied["usr/include/postgresql/16/server/extension/vector/" + name] = "src/" + name
for path in tree:
    if path.startswith("sql/") and path.endswith(".sql"):
        name = "vector--0.8.7.sql" if path == "sql/vector.sql" else path[4:]
        copied[ext + name] = path

installed = {k: v for k, v in built.items() if k.startswith("usr/")}
compiled = installed.keys() - copied.keys()
assert len(copied) == 48 and len(compiled) == 21
assert "usr/lib/postgresql/16/lib/vector.so" in compiled
assert sum(k.endswith(".bc") for k in compiled) == 20
for key, src in copied.items():
    assert installed[key] == tree[src]
print(sum(map(len, tree.values())), sum(map(len, installed.values())))
lines = ["path\tbytes\tsha256\tsource_member"]
for path, data in sorted(installed.items()):
    lines.append(f"{path}\t{len(data)}\t{sha256(data).hexdigest()}\t{copied.get(path, '-')}")
index = docs / "image-inventory/pgvector.tsv"
assert index.read_text(encoding="utf-8") == "\n".join(lines) + "\n"
'@ | python3.12.exe -I -B -
if ($LASTEXITCODE) { throw 'pgvector correspondence failed' }
openspec.cmd validate rg-p0-deps --strict
~~~
