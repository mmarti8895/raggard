"""Reproduce the Native-35 source notice supplement offline for review."""

import io
import json
import tarfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from evaluation.dependencies.native_inventory import OUT, checked


def _manifest(name, sha):
    data = (OUT / name).read_bytes().replace(b"\r\n", b"\n")
    return json.load(checked(data, sha))


def _read(archive: tarfile.TarFile, name: str) -> bytes:
    member = archive.getmember(name)
    if not member.isfile():
        raise ValueError(f"expected regular file: {name}")
    stream = archive.extractfile(member)
    assert stream is not None
    with stream:
        return stream.read()


def _members(path, sha, prefix, notices):
    data = checked(path.read_bytes(), sha)
    with tarfile.open(fileobj=data) as archive:
        for name, expected in notices.items():
            raw = _read(archive, name)
            yield f"{prefix}/{name}", checked(raw, expected).getvalue()
        if path.name == "orjson.tar.gz":
            header = _read(archive, "orjson-3.13.0/include/yyjson/yyjson.h")
            license_text = header[: header.index(b"*/") + 2]
            yield (
                "headers/yyjson.h.txt",
                checked(
                    license_text,
                    "14ced93743da860dc7b565b9f073fa5cba103132ff5d42048cdfccacd1b79ffc",
                ).getvalue(),
            )


def build(base: Path) -> bytes:
    inventory = _manifest(
        "wheel-native.json",
        "463dbb25f4fa3ed2650eb140ff7061c6bb1afc37a39276e6a98d50be3d9ccd10",
    )
    sources = _manifest(
        "sources.json",
        "d61c94f8fddb6e7d5b3f5667b05fb1983a403a013ed1b236a2c72ae239130d94",
    )
    candidates = _manifest(
        "build-inputs.json",
        "8782e079e1fe9a8589c817fae8992a322b611a59097515aede5efa0e06189141",
    )
    upstream = _manifest(
        "wit-notices.json",
        "f9f43da978c507b537c74e63ed01d94bd002a1f2d27d53794462c258d9a706da",
    )

    entries = {}
    crates = base / "native-33/rg-native33-crates"
    archives = base / "native-33/rg-native33-sources"
    for crate in inventory["crates"]:
        path = crates / f"{crate['name']}-{crate['version']}.crate"
        entries.update(_members(path, crate["sha256"], "crates", crate["notices"]))
    for source in sources:
        name = source["name"]
        path = archives / f"{name}.tar.gz"
        notices = inventory["source_notices"][name]
        entries.update(_members(path, source["sha256"], "sdists", notices))
    for candidate in candidates:
        name = candidate["package"]
        if name in ("libffi", "libyaml"):
            path = archives / f"{name}.tag.gz"
            entries.update(
                _members(
                    path,
                    candidate["archive_sha256"],
                    "candidates",
                    candidate["members"],
                )
            )
    for record in upstream:
        name = record["url"].rsplit("/", 1)[1]
        raw = (base / "native-35" / name).read_bytes()
        if len(raw) != record["size"]:
            raise ValueError(f"size mismatch for {name}")
        entries[f"upstream/wit-bindgen-rt-0.39.0/{name}"] = checked(
            raw, record["sha256"]
        ).getvalue()

    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        for name, data in sorted(entries.items()):
            info = ZipInfo(name)
            info.create_system = 3
            archive.writestr(info, data)
    return output.getvalue()
