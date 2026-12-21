"""Prepare a private OCI layout from the four reviewed CPython layers, offline."""

import argparse
import io
import json
import tarfile
from pathlib import Path

import inventory

SOURCE = "sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4"
OCI = "application/vnd.oci.image."
LIB = "usr/local/lib/python3.12/"
EXCLUDE = (
    "usr/local/bin/pip",
    "usr/local/bin/pip3",
    "usr/local/bin/pip3.12",
    LIB + "ensurepip",
    LIB + "site-packages/pip",
    LIB + "site-packages/pip-25.0.1.dist-info",
)


def encode(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def filtered(raw: bytes) -> bytes:
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        entries = archive.getmembers()
        keep = [
            entry
            for entry in entries
            if not any(
                entry.name == path or entry.name.startswith(path + "/")
                for path in EXCLUDE
            )
        ]
        if len(keep) == len(entries):
            return raw
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode="w") as result:
            for entry in keep:
                result.addfile(
                    entry, archive.extractfile(entry) if entry.isfile() else None
                )
        return output.getvalue()


def build(cache: Path, destination: Path) -> None:
    manifest = (inventory.REGISTRY / "py.json").read_bytes()
    if inventory.digest(manifest) != SOURCE:
        raise ValueError("Unexpected contracts manifest")
    source = json.loads(manifest)
    config = (inventory.REGISTRY / "py.config.json").read_bytes()
    if inventory.digest(config) != source["config"]["digest"]:
        raise ValueError("Unexpected contracts configuration")
    original = json.loads(config)
    blobs: dict[str, bytes] = {}

    def descriptor(data: bytes, media: str) -> dict:
        digest = inventory.digest(data)
        blobs[digest] = data
        return {"mediaType": media, "size": len(data), "digest": digest}

    layers = []
    diffs = []
    pairs = zip(source["layers"], original["rootfs"]["diff_ids"], strict=True)
    for number, (item, diff) in enumerate(pairs, 1):
        with (cache / f"contracts-{number}.tgz").open("rb") as stream:
            compressed = stream.read(item["size"] + 1)
        raw = inventory.verified_tar(item, diff, compressed)
        cleaned = filtered(raw)
        if cleaned == raw:
            layers.append(descriptor(compressed, inventory.MEDIA))
            diffs.append(diff)
        else:
            layers.append(descriptor(cleaned, OCI + "layer.v1.tar"))
            diffs.append(inventory.digest(cleaned))

    runtime = {
        "architecture": "amd64",
        "os": "linux",
        "config": {**original["config"], "User": "1000:1000"},
        "rootfs": {"type": "layers", "diff_ids": diffs},
    }
    image: dict = {
        "schemaVersion": 2,
        "mediaType": OCI + "manifest.v1+json",
        "config": descriptor(encode(runtime), OCI + "config.v1+json"),
        "layers": layers,
    }
    index = {
        "schemaVersion": 2,
        "mediaType": OCI + "index.v1+json",
        "manifests": [descriptor(encode(image), image["mediaType"])],
    }
    destination.mkdir(mode=0o700)
    folder = destination / "blobs/sha256"
    folder.mkdir(parents=True)
    for digest, data in blobs.items():
        (folder / digest.removeprefix("sha256:")).write_bytes(data)
    (destination / "oci-layout").write_bytes(encode({"imageLayoutVersion": "1.0.0"}))
    (destination / "index.json").write_bytes(encode(index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build(args.cache, args.destination)
