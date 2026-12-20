"""Compare MCP's active wheel graph with the historical audience fixture."""

import hashlib
import json
import re
import unittest
from pathlib import Path

from evaluation.dependencies import verified_profile


def check_closure(bom, lock, receipt, archive):
    edges = {row["ref"]: row["dependsOn"] for row in bom["dependencies"]}
    components = {row["bom-ref"]: row for row in bom["components"]}
    active = {}
    pending = {"mcp"}
    while pending:
        ref = pending.pop()
        item = components[ref]
        props = {p["name"]: p["value"] for p in item["properties"]}
        active[ref] = (
            item["version"],
            props["raggard:wheel"],
            item["hashes"][0]["content"],
        )
        pending.update(set(edges[ref]) - active.keys())

    wheels = {filename: digest for _, filename, digest in active.values()}
    if archive != wheels:
        raise ValueError("MCP archive differs from active graph")
    packages = sorted(
        (re.sub(r"[-_.]+", "-", p["name"].lower()), p["version"])
        for p in receipt["packages"]
    )
    if packages != sorted((name, item[0]) for name, item in active.items()):
        raise ValueError("historical MCP packages differ from active graph")
    sdk = Path(receipt["wheel"]).name
    if (sdk, receipt["wheel_sha256"]) != active["mcp"][1:]:
        raise ValueError("MCP fixture wheel differs from active selection")

    pins = {}
    for line in lock.replace("\\\n", " ").splitlines():
        if line.startswith((" ", "#")):
            continue
        pin, *options = line.split()
        if pin in pins:
            raise ValueError("duplicate lock entry")
        pins[pin] = options
    if set(pins) != {f"{name}=={version}" for name, version in packages}:
        raise ValueError("MCP lock differs from historical packages")
    for name, (version, _, digest) in active.items():
        if f"--hash=sha256:{digest}" not in pins[f"{name}=={version}"]:
            raise ValueError("MCP wheel digest absent from lock entry")
    return len(wheels)


class McpClosure(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        execution = root / "docs/phase0/execution"
        inventory = verified_profile.INVENTORY.read_bytes()
        verified_profile.verified(
            (verified_profile.HERE / "postgres.in").read_text("utf-8"),
            (verified_profile.HERE / "postgres.lock").read_text("utf-8"),
            inventory,
        )
        self.bom = json.loads(inventory)
        inputs = json.loads(
            (execution / "compatibility-04/input-hashes.json").read_bytes()
        )
        lock = "docs/phase0/dependency-results/resolution/mcp.lock"
        evidence = "docs/phase0/dependency-results/mcp-tests/evidence.json"
        for path in (lock, evidence):
            data = (root / path).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(data).hexdigest(), inputs[path]["sha256"])
        self.lock = (root / lock).read_text("utf-8")
        self.receipt = json.loads((root / evidence).read_bytes())
        self.archive = json.loads(
            (execution / "mcp-closure-46/wheels.json").read_bytes()
        )

    def test_all_historical_packages_have_matching_active_wheels(self):
        self.assertEqual(
            check_closure(self.bom, self.lock, self.receipt, self.archive), 28
        )

    def test_reject_missing_and_changed_archive_wheels(self):
        archive = self.archive.copy()
        wheel, digest = archive.popitem()
        for invalid in (archive, {**archive, wheel: digest[::-1]}):
            with self.assertRaisesRegex(ValueError, "archive"):
                check_closure(self.bom, self.lock, self.receipt, invalid)

    def test_lock_hash_belongs_to_its_package(self):
        a, b = list(self.archive.values())[:2]
        swapped = self.lock.replace(a, "HOLD").replace(b, a).replace("HOLD", b)
        with self.assertRaisesRegex(ValueError, "lock"):
            check_closure(self.bom, swapped, self.receipt, self.archive)

    def test_reject_different_lock_versions(self):
        changed = self.lock.replace("mcp==2.3.0", "mcp==0")
        with self.assertRaisesRegex(ValueError, "MCP lock"):
            check_closure(self.bom, changed, self.receipt, self.archive)

    def test_reject_duplicate_lock_entry(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check_closure(self.bom, self.lock + self.lock, self.receipt, self.archive)

    def test_reject_historical_package_drift(self):
        packages = self.receipt["packages"]
        for rows in (
            packages[:-1],
            packages + [packages[0]],
            [dict(packages[0], version="0"), *packages[1:]],
        ):
            with self.assertRaisesRegex(ValueError, "packages"):
                check_closure(
                    self.bom, self.lock, dict(self.receipt, packages=rows), self.archive
                )

    def test_reject_different_mcp_wheel_in_fixture(self):
        for key in ("wheel", "wheel_sha256"):
            with self.assertRaisesRegex(ValueError, "fixture wheel"):
                changed = dict(self.receipt)
                changed[key] += "x"
                check_closure(self.bom, self.lock, changed, self.archive)
