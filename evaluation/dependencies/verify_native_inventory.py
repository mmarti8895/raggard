"""Offline replay against the selected, hash-bound archives."""

import json
import os
import tarfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from evaluation.dependencies import native_inventory as native


class NativeInventory(unittest.TestCase):
    def test_cryptography_sources(self):
        receipt = json.loads((native.OUT / "crypto/receipt.json").read_bytes())
        sources = json.loads((native.OUT / "sources.json").read_bytes())
        [crypto] = [s for s in sources if s["name"] == "cryptography"]
        path = Path(os.environ["RG_NATIVE_SOURCES"]) / "cryptography.tar.gz"
        data = native.checked(path.read_bytes(), crypto["sha256"])
        self.assertEqual(len(receipt["local_crates"]), 7)
        files = dict(receipt["shared_files_sha256"])
        for crate in receipt["local_crates"]:
            files.update(crate["files"])
        self.assertEqual(len(files), 63)
        with tarfile.open(fileobj=data) as archive:
            for member, expected in files.items():
                payload = archive.extractfile(
                    "cryptography-" + crypto["version"] + "/" + member
                ).read()
                self.assertEqual(native.digest(payload), expected)
        bom = json.loads((native.OUT / "python.cdx.json").read_bytes())
        [component] = [c for c in bom["components"] if c["name"] == "cryptography"]
        [filename] = [
            p["value"] for p in component["properties"] if p["name"] == "raggard:wheel"
        ]
        raw = (Path(os.environ["RG_WHEELS"]) / filename).read_bytes()
        record = receipt["openssl"]
        with ZipFile(native.checked(raw, component["hashes"][0]["content"])) as wheel:
            [license_path] = [
                p for p in wheel.namelist() if p.endswith("/LICENSE.APACHE")
            ]
            self.assertEqual(
                native.digest(wheel.read(license_path)[: record["license_bytes"]]),
                record["license_sha256"],
            )
            [sbom] = [p for p in wheel.namelist() if p.endswith("/sboms/sbom.json")]
            [openssl] = json.loads(wheel.read(sbom))["components"]
            self.assertIn(
                {"alg": "SHA-256", "content": record["source_sha256"]},
                openssl["hashes"],
            )

    def test_advisory_reconciliation(self):
        directory = native.OUT / "advisory"

        def rows(name):
            return json.loads((directory / (name + ".json")).read_bytes())

        checks = {
            (r["source"], r["cve"]): r["status"]
            for name in ["tracker", "refetch", "crosschecks"]
            for r in rows(name)
            if "status" in r
        }
        self.assertEqual(len(checks), 112)
        self.assertEqual(
            set(checks), {(r["source"], r["cve"]) for r in rows("tracker")}
        )
        comparisons = rows("source-comparison")
        self.assertEqual(
            checks, {(r["source"], r["cve"]): r["status"] for r in comparisons}
        )
        self.assertEqual(
            sum(
                r["comparison"] == "only replacement meets source version"
                for r in comparisons
            ),
            36,
        )

    def test_archive_profile(self):
        directory = Path(os.environ["RG_ARCHIVES"])
        host = native.OUT / "host"
        inventory = json.loads((host / "inventory.json").read_bytes())
        report = json.loads((host / "replacements.json").read_bytes())
        for file, field in [
            ("InRelease", "release_sha256"),
            ("Packages.xz", "index_sha256"),
        ]:
            native.checked((directory / file).read_bytes(), report[field])
        replacements = report["security_replacements"]
        self.assertEqual(len({r["name"] for r in replacements}), 18)
        historical = report["historical_optional_only"]
        self.assertEqual(set(historical["matches"]), {"libLLVM-17.so.1"})
        for r in [*replacements, historical]:
            raw = (directory / (r["name"] + ".deb")).read_bytes()
            native.checked(raw, r["sha256"])
            self.assertEqual(len(raw), r["size"])
        candidates = inventory["soname_candidates"]
        self.assertEqual(
            {k for k, v in candidates.items() if not v},
            {"libLLVM.so.19.1", "libxslt.so.1"},
        )
        wheels = json.loads((native.OUT / "wheel-native.json").read_bytes())
        for member in wheels["elf"]:
            for required in member["needed"]:
                [path] = candidates[required]
                self.assertIn(path, inventory["host_elf"])
        expected = {
            name: inventory["host_elf"][path]["package"]
            for name, paths in candidates.items()
            for path in paths
            if path in inventory["host_elf"]
        }
        self.assertEqual(len(expected), 49)
        for r in replacements:
            self.assertEqual(
                inventory["host_packages"][r["name"]]["version"], r["previous"]
            )
            self.assertEqual(
                set(r["matches"]), {k for k, v in expected.items() if v == r["name"]}
            )
            for member in r["matches"].values():
                for needed in member["needs"]:
                    self.assertTrue(candidates[needed])
        self.assertCountEqual(
            [r["name"] for r in replacements if not r["notices"]],
            ["libgcc-s1", "libstdc++6"],
        )
        self.assertEqual(sum(len(r["matches"]) for r in replacements), 26)

    def test_replay(self):
        result = native.build(
            Path(os.environ["RG_WHEELS"]),
            Path(os.environ["RG_NATIVE_SOURCES"]),
            Path(os.environ["RG_CRATES"]),
        )
        self.assertEqual(len(result["wheel_notices"]), 60)
        self.assertEqual(sum(map(len, result["wheel_notices"].values())), 74)
        self.assertTrue(all(result["wheel_notices"].values()))
        self.assertFalse(
            any(
                p.endswith("/")
                for notices in result["wheel_notices"].values()
                for p in notices
            )
        )
        self.assertEqual(len(result["elf"]), 14)
        self.assertEqual(len(result["source_notices"]), 12)
        self.assertEqual(
            {e["wheel"] for e in result["elf"]}, set(result["source_notices"])
        )
        self.assertEqual(sum(len(e["needed"]) for e in result["elf"]), 41)
        self.assertEqual(sum(map(len, result["source_notices"].values())), 64)
        self.assertEqual(len(result["crates"]), 186)
        self.assertEqual(sum(len(r["owners"]) for r in result["crates"]), 234)
        self.assertEqual(
            [r["name"] for r in result["crates"] if not r["notices"]],
            ["wit-bindgen-rt"],
        )
        self.assertEqual(sum(len(r["notices"]) for r in result["crates"]), 344)
        self.assertEqual(
            result, json.loads((native.OUT / "wheel-native.json").read_bytes())
        )

    def test_wit_revision(self):
        rows = json.loads((native.OUT / "wheel-native.json").read_bytes())["crates"]
        [wit] = [r for r in rows if r["name"] == "wit-bindgen-rt"]
        stem = wit["name"] + "-" + wit["version"]
        data = native.checked(
            (Path(os.environ["RG_CRATES"]) / (stem + ".crate")).read_bytes(),
            wit["sha256"],
        )
        with tarfile.open(fileobj=data) as archive:
            revision = json.load(archive.extractfile(stem + "/.cargo_vcs_info.json"))[
                "git"
            ]["sha1"]
        files = json.loads((native.OUT / "wit-notices.json").read_bytes())
        self.assertCountEqual(
            [r["url"] for r in files],
            [
                f"https://raw.githubusercontent.com/bytecodealliance/wit-bindgen/{revision}/{filename}"
                for filename in [
                    "LICENSE-APACHE",
                    "LICENSE-Apache-2.0_WITH_LLVM-exception",
                    "LICENSE-MIT",
                ]
            ],
        )

    def test_integrity(self):
        with self.assertRaisesRegex(ValueError, "digest"):
            native.checked(b"wrong", "0" * 64)
        with self.assertRaisesRegex(ValueError, "identity"):
            native.check_package({"name": "example", "version": "2"}, "example", "1")
