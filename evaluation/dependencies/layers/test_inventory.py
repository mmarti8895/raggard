import gzip
import io
import json
import runpy
import tarfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request

import inventory as inv


def fixture(status=True):
    f = io.BytesIO()
    data = b"Package: demo\nVersion: 1\nArchitecture: amd64\nStatus: install ok installed\n\nPackage: removed\nStatus: deinstall ok config-files\n"
    with tarfile.open(fileobj=f, mode="w") as tar:
        member = tarfile.TarInfo("var/lib/dpkg/status" if status else "other")
        member.size = len(data)
        tar.addfile(member, io.BytesIO(data))
    compressed = gzip.compress(f.getvalue())
    descriptor = {
        "size": len(compressed),
        "digest": inv.digest(compressed),
        "mediaType": inv.MEDIA,
    }
    return descriptor, inv.digest(f.getvalue()), compressed


class LayerTests(unittest.TestCase):
    def test_exact_digests_and_snapshot(self):
        desc, diff, blob = fixture()
        self.assertEqual(
            inv.inspect_layer(desc, diff, blob)["packages"], ["demo\tamd64\t1"]
        )
        self.assertNotIn("packages", inv.inspect_layer(*fixture(False)))
        for change in ({"size": 1}, {"digest": "other"}, {"mediaType": "wrong"}):
            with self.assertRaises(ValueError):
                inv.inspect_layer(desc | change, diff, blob)
        with self.assertRaises(ValueError):
            inv.inspect_layer(desc, "wrong", blob)
        with patch.object(inv, "MAX_RAW", 1), self.assertRaises(ValueError):
            inv.inspect_layer(desc, diff, blob)

    def test_redirect(self):
        req = Request("https://registry-1.docker.io/v2/example")
        req.add_unredirected_header("Authorization", "synthetic")
        handler = inv.Redirect()
        self.assertFalse(
            handler.redirect_request(
                req, None, 307, "", {}, "https://production.cloudfront.docker.com/a"
            ).has_header("Authorization")
        )
        for url in (
            "http://production.cloudfront.docker.com/a",
            "https://elsewhere.invalid/",
        ):
            with self.assertRaises(ValueError):
                handler.redirect_request(req, None, 307, "", {}, url)

    def test_download_errors_redacted(self):
        with patch.object(inv.CLIENT, "open", return_value=io.BytesIO(b"abcde")):
            self.assertEqual(inv.get(Request("https://example.invalid"), 3), b"abcd")
        with (
            patch.object(inv.CLIENT, "open", side_effect=TimeoutError("private")),
            self.assertRaisesRegex(RuntimeError, "^Download failed$"),
        ):
            inv.get(Request("https://example.invalid"), 3)

    def test_compose_binding_and_limits(self):
        desc, diff, blob = fixture()
        config = json.dumps({"rootfs": {"diff_ids": [diff]}}).encode()
        manifest = json.dumps(
            {"config": {"digest": inv.digest(config)}, "layers": [desc]}
        ).encode()
        image = "docker.io/library/node@" + inv.digest(manifest)
        with (
            patch.object(Path, "read_bytes", side_effect=[manifest, config]),
            patch.object(inv, "get", side_effect=[b'{"token":"fixture"}', blob]),
        ):
            record = inv.profile("node", image)
            self.assertEqual(record["layers"][0]["diff_id"], diff)
        for pair in ([b"x"], [manifest, b"y"]):
            with (
                patch.object(Path, "read_bytes", side_effect=pair),
                self.assertRaises(ValueError),
            ):
                inv.profile("node", image)
        with (
            patch.object(inv, "MAX_BLOB", 1),
            patch.object(Path, "read_bytes", side_effect=[manifest, config]),
            patch.object(inv, "get", return_value=b'{"token":"fixture"}'),
            self.assertRaises(ValueError),
        ):
            inv.profile("node", image)

    def test_main(self):
        with (
            patch.object(inv, "profile", return_value={"layers": []}),
            patch("builtins.print") as output,
        ):
            inv.main()
            self.assertEqual(
                set(json.loads(output.call_args.args[0])),
                {"nexus", "postgres", "contracts"},
            )
        with (
            patch.object(Path, "read_bytes", return_value=b"{}"),
            self.assertRaises(KeyError),
        ):
            runpy.run_path(inv.__file__, run_name="__main__")

    def test_retained_layers_match_every_compose_pin(self):
        observed = json.loads(
            (inv.REGISTRY.parents[1] / "layers/observed.json").read_bytes()
        )
        services = json.loads(inv.COMPOSE.read_bytes())["services"]
        self.assertEqual(services.keys(), observed.keys())
        for service, alias, count, expanded, snapshots in (
            ("contracts", "py", 4, 128996864, [88, 92, 105]),
            ("nexus", "node", 5, 228673536, [88, 88, 88]),
            ("postgres", "pg", 16, 464105472, [88, 110, 110, 112, 115, 155, 155]),
        ):
            image = observed[service]
            self.assertEqual(image["image"], services[service]["image"])
            manifest = (inv.REGISTRY / f"{alias}.json").read_bytes()
            self.assertEqual(inv.digest(manifest), image["image"].split("@")[1])
            config = (inv.REGISTRY / f"{alias}.config.json").read_bytes()
            self.assertEqual(
                inv.digest(config), json.loads(manifest)["config"]["digest"]
            )
            layers = image["layers"]
            self.assertEqual(len(layers), count)
            self.assertEqual(
                [(l["digest"], l["bytes"]) for l in layers],
                [(l["digest"], l["size"]) for l in json.loads(manifest)["layers"]],
            )
            self.assertEqual(
                [l["diff_id"] for l in layers], json.loads(config)["rootfs"]["diff_ids"]
            )
            records = [r["packages"] for r in layers if "packages" in r]
            self.assertEqual([len(items) for items in records], snapshots)
            self.assertEqual(sum(layer["expanded_bytes"] for layer in layers), expanded)
        self.assertIn(
            "postgresql-16\tamd64\t16.16-1.pgdg12+1",
            observed["postgres"]["layers"][-1]["packages"],
        )
