"""Compare private source distributions with public trees and locked crate archives."""

import base64
import hashlib
import io
import json
import posixpath
import tarfile
import tomllib
import unittest
from zipfile import ZipFile

from evaluation.dependencies.native40.verify_artifacts import (
    CACHE,
    DOCS,
    PINS,
    SOURCES,
    read_pin,
    source,
    wheel,
)
from evaluation.dependencies.native_inventory import checked, digest

BASE = CACHE / "native-40"
RECEIPT = json.load(
    checked(
        (DOCS / "native-40/sources.json").read_bytes().replace(b"\r\n", b"\n"),
        "362a0cebcc5cf7ecb0ddcf7cebdf0ee163d0afde18b743ccb1b53dd97bfa48de",
    )
)
ADDITIONS = {
    "gimli-0.34.0",
    "unwinding-0.2.10",
    "portable-atomic-1.13.0",
    "crunchy-0.2.4",
}


def blob(data: bytes) -> str:
    return hashlib.sha1(
        b"blob %d\0" % len(data) + data, usedforsecurity=False
    ).hexdigest()


def files(data: bytes) -> dict[str, bytes]:
    result = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for entry in archive:
            if entry.isfile():
                stream = archive.extractfile(entry)
                assert stream is not None
                path = entry.name.split("/", 1)[1]
                assert path not in result
                result[path] = stream.read()
    return result


class Sources(unittest.TestCase):
    def test_releases(self) -> None:
        for name, row in RECEIPT.items():
            with self.subTest(name=name):
                replies = {
                    label: json.loads(
                        read_pin(BASE / f"{name}-{label}.json", sha, 3000000)
                    )
                    for label, sha in row["responses"].items()
                }
                ref, commit, tree = replies["ref"], replies["commit"], replies["tree"]
                self.assertEqual(ref["ref"], "refs/tags/" + row["tag"])
                self.assertEqual(ref["object"]["type"], "commit")
                self.assertEqual(
                    {ref["object"]["sha"], commit["sha"], tree["sha"]},
                    {row["revision"]},
                )
                self.assertEqual(
                    commit["verification"]["reason"], row["commit_verification"]
                )
                self.assertEqual(commit["tree"]["sha"], row["root_tree"])
                self.assertFalse(tree["truncated"])
                git = {i["path"]: i["sha"] for i in tree["tree"] if i["type"] == "blob"}
                self.assertEqual(len(git), row["git_blobs"])
                src = files(source(name))
                self.assertEqual(len(src), row["sdist_files"])
                self.assertEqual(len(src.keys() & git.keys()), row["overlap"])
                self.assertEqual(
                    sorted(
                        k
                        for k in src.keys() - git.keys()
                        if not k.startswith("include/cargo/")
                    ),
                    row["sdist_only"],
                )
                with ZipFile(io.BytesIO(wheel(name))) as z:
                    members = {
                        i.filename: z.read(i) for i in z.infolist() if not i.is_dir()
                    }
                self.assertEqual(len(members), row["wheel_files"])
                self.assertEqual(
                    sorted(k for k, v in members.items() if v not in src.values()),
                    row["wheel_only"],
                )
                prefix = PINS[name]["sdist"].removesuffix(".tar.gz") + ".dist-info/"
                self.assertEqual(members[prefix + "METADATA"], src["PKG-INFO"])
                self.assertIn(
                    row["generator"], members[prefix + "WHEEL"].decode().splitlines()
                )
                if name == "orjson":
                    self.assertEqual(
                        blob(src[".cargo/config.toml"]), git["ci/sdist.toml"]
                    )
                if name == "cffi":
                    self.check_links(git, src)
                if "cargo" in replies:
                    original = base64.b64decode(replies["cargo"]["content"])
                    self.assertEqual(blob(original), row["cargo_blob"])
                    self.assertEqual(
                        src["Cargo.toml"],
                        original.replace(
                            b"\n[lib]", b'readme = "README.md"\n\n[lib]', 1
                        ),
                    )
                    src["Cargo.toml"] = original
                    for kind in ("sdist", "wheel"):
                        self.assertEqual(
                            PINS[name][kind + "_verification"]["revision"],
                            row["revision"],
                        )
                self.assertEqual(
                    sorted(
                        k for k in src.keys() & git.keys() if blob(src[k]) != git[k]
                    ),
                    [],
                )

    def check_links(self, git: dict[str, str], src: dict[str, bytes]) -> None:
        tag = read_pin(
            SOURCES / "cffi.tag.gz",
            "901173b28efe1e11773899da3fa19232ee891f42695ac9653fc7e2d324a6a53b",
        )
        with tarfile.open(fileobj=io.BytesIO(tag)) as archive:
            links = {i.name.split("/", 1)[1]: i.linkname for i in archive if i.issym()}
        self.assertEqual(len(links), 8)
        for path, target in links.items():
            resolved = posixpath.normpath(
                posixpath.join(posixpath.dirname(path), target)
            )
            self.assertEqual(src[path], src[resolved])
            src[path] = target.encode()
            self.assertEqual(blob(src[path]), git[path])

    def test_wheel_sboms(self) -> None:
        for name in ("orjson", "ormsgpack"):
            lock = tomllib.loads(files(source(name))["Cargo.lock"].decode())
            locked = {
                f"{i['name']}-{i['version']}": i["checksum"]
                for i in lock["package"]
                if "checksum" in i
            }
            with ZipFile(io.BytesIO(wheel(name))) as z:
                (path,) = [p for p in z.namelist() if p.endswith(".cyclonedx.json")]
                components = json.loads(z.read(path))["components"]
            for item in components:
                key = f"{item['name']}-{item['version']}"
                self.assertEqual(
                    item["hashes"], [{"alg": "SHA-256", "content": locked.pop(key)}]
                )
            lock_only = {
                "orjson": {"gimli-0.34.0", "unwinding-0.2.10"},
                "ormsgpack": {
                    "crunchy-0.2.4",
                    "portable-atomic-1.13.0",
                    "serde_derive-1.0.229",
                },
            }
            self.assertEqual(set(locked), lock_only[name])

    def test_locked_sources(self) -> None:
        matched = omitted = 0
        for name, count in (("orjson", 22), ("ormsgpack", 32)):
            src = files(source(name))
            lock = tomllib.loads(src["Cargo.lock"].decode())
            crates = {
                f"{i['name']}-{i['version']}": i["checksum"]
                for i in lock["package"]
                if "checksum" in i
            }
            self.assertEqual(len(crates), count)
            if name == "orjson":
                self.assertEqual(
                    {k.split("/")[2] for k in src if k.startswith("include/cargo/")},
                    crates.keys(),
                )
            for pkg, sha in crates.items():
                folder = (
                    BASE if pkg in ADDITIONS else CACHE / "native-33/rg-native33-crates"
                )
                raw = files(read_pin(folder / (pkg + ".crate"), sha))
                self.assertIn("Cargo.toml", raw)
                if name == "orjson":
                    prefix = f"include/cargo/{pkg}/"
                    vendored = {
                        k[len(prefix) :]: v
                        for k, v in src.items()
                        if k.startswith(prefix)
                    }
                    manifest = json.loads(vendored.pop(".cargo-checksum.json"))
                    self.assertEqual(manifest["package"], sha)
                    self.assertEqual(
                        manifest["files"], {k: digest(v) for k, v in vendored.items()}
                    )
                    removed = raw.keys() - vendored.keys()
                    self.assertTrue(
                        {posixpath.basename(k) for k in removed}
                        <= {".gitignore", ".gitattributes"}
                    )
                    self.assertEqual(
                        vendored, {k: v for k, v in raw.items() if k not in removed}
                    )
                    omitted += len(removed)
                    matched += len(vendored)
        self.assertEqual((matched, omitted), (1130, 14))
