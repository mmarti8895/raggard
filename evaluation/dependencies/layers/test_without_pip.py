import gzip
import io
import json
import runpy
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import inventory
import without_pip
from test_members import layer


class SchemaImage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.out = self.base / "review"
        self.lib = "usr/local/lib/python3.12/"
        aliases = io.BytesIO()
        with tarfile.open(fileobj=aliases, mode="w") as tar:
            for name in ("pip", "python"):
                link = tarfile.TarInfo("usr/local/bin/" + name)
                link.type = tarfile.SYMTYPE
                link.linkname = name + "3"
                tar.addfile(link)
        raw_layers = [
            layer(("etc/os-release", b"base")),
            layer(
                ("usr/local/bin/python3", b"keep"),
                (self.lib + "pipes.py", b"keep too"),
                (self.lib + "site-packages/pip/_vendor/requests/utils.py", b"omit"),
                (self.lib + "site-packages/pip-25.0.1.dist-info/METADATA", b"omit"),
                (self.lib + "ensurepip/_bundled/pip.whl", b"omit"),
                ("usr/local/bin/pip3.12", b"omit"),
                ("usr/local/bin/pip3", b"omit"),
            ),
            aliases.getvalue(),
        ]
        config = {
            "architecture": "amd64",
            "os": "linux",
            "config": {"Env": ["LANG=C.UTF-8"]},
            "history": [{"created_by": "original"}],
            "rootfs": {
                "type": "layers",
                "diff_ids": list(map(inventory.digest, raw_layers)),
            },
        }
        encoded = json.dumps(config).encode()
        (self.base / "py.config.json").write_bytes(encoded)
        layers = []
        for i, raw in enumerate(raw_layers, 1):
            blob = gzip.compress(raw)
            (self.base / f"contracts-{i}.tgz").write_bytes(blob)
            layers.append(
                {
                    "digest": inventory.digest(blob),
                    "size": len(blob),
                    "mediaType": inventory.MEDIA,
                }
            )
        source = json.dumps(
            {"config": {"digest": inventory.digest(encoded)}, "layers": layers}
        ).encode()
        (self.base / "py.json").write_bytes(source)
        self.enterContext(patch.object(inventory, "REGISTRY", self.base))
        self.enterContext(patch.object(without_pip, "SOURCE", inventory.digest(source)))

    def blob(self, descriptor):
        data = (
            self.out / "blobs/sha256" / descriptor["digest"].split(":")[1]
        ).read_bytes()
        self.assertEqual(inventory.digest(data), descriptor["digest"])
        self.assertEqual(len(data), descriptor["size"])
        return data

    def test_every_delivered_layer_omits_installed_and_bundled_pip(self):
        without_pip.build(self.base, self.out)
        index = json.loads((self.out / "index.json").read_bytes())
        manifest = json.loads(self.blob(index["manifests"][0]))
        config = json.loads(self.blob(manifest["config"]))
        self.assertNotIn("history", config)
        self.assertEqual(config["config"]["User"], "1000:1000")
        entries: dict[str, tarfile.TarInfo] = {}
        for item, diff in zip(
            manifest["layers"], config["rootfs"]["diff_ids"], strict=True
        ):
            blob = self.blob(item)
            raw = (
                gzip.decompress(blob) if item["mediaType"] == inventory.MEDIA else blob
            )
            self.assertEqual(inventory.digest(raw), diff)
            self.assertNotIn(b"omit", raw)
            with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
                entries.update((entry.name, entry) for entry in tar)
        alias = entries["usr/local/bin/python"]
        self.assertTrue(alias.issym())
        self.assertEqual(alias.linkname, "python3")
        self.assertEqual(
            list(entries),
            [
                "etc/os-release",
                "usr/local/bin/python3",
                self.lib + "pipes.py",
                "usr/local/bin/python",
            ],
        )
        with self.assertRaises(FileExistsError):
            without_pip.build(self.base, self.out)

    def test_untrusted_inputs_never_produce_a_layout(self):
        for name in ("py.json", "py.config.json", "contracts-3.tgz"):
            path = self.base / name
            original = path.read_bytes()
            path.write_bytes(original + b"x")
            with self.subTest(name=name), self.assertRaises(ValueError):
                without_pip.build(self.base, self.out)
            self.assertFalse(self.out.exists())
            path.write_bytes(original)

    def test_command_rejects_unpinned_manifest(self):
        with (
            patch.object(
                sys, "argv", ["without_pip.py", str(self.base), str(self.out)]
            ),
            self.assertRaisesRegex(ValueError, "manifest"),
        ):
            runpy.run_path(without_pip.__file__, run_name="__main__")
        self.assertFalse(self.out.exists())
