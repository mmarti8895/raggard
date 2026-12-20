import io
import json
import runpy
import sys
import unittest
from contextlib import redirect_stderr
from dataclasses import dataclass, fields
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from raggard.contracts.evidence import Binding, Citation, Locator
from raggard.contracts.query import schema_json


class ExportCheck(unittest.TestCase):
    def invoke(self, directory, *args):
        errors = io.StringIO()
        with (
            patch.object(sys, "argv", ["export", *args]),
            patch.object(Path, "cwd", return_value=directory),
            redirect_stderr(errors),
            self.assertRaises(SystemExit) as exit_status,
        ):
            runpy.run_module("raggard.contracts.export", run_name="__main__")
        return exit_status.exception.code, errors.getvalue()

    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.schemas = self.root / "docs/contracts"
        self.schemas.mkdir(parents=True)
        self.query = self.schemas / "local-query.schema.json"
        self.evidence = self.schemas / "local-evidence.schema.json"

    def test_check_reports_missing_without_writing(self):
        status, message = self.invoke(self.root, "--check")
        self.assertEqual(status, 1)
        self.assertIn(self.query.name, message)
        self.assertIn(self.evidence.name, message)
        self.assertEqual(list(self.schemas.iterdir()), [])

    def test_existing_checkout_passes(self):
        self.assertEqual(
            self.invoke(Path(__file__).resolve().parents[2], "--check"), (0, "")
        )

    def test_only_explicit_check_is_valid(self):
        for args in [(), ("--ch",), ("--write",)]:
            self.assertEqual(self.invoke(self.root, *args)[0], 2)

    def test_drift_is_byte_exact_except_uniform_windows_line_endings(self):
        canonical = schema_json().encode()
        self.evidence.write_bytes(
            (
                Path(__file__).resolve().parents[2]
                / "docs/contracts"
                / self.evidence.name
            ).read_bytes()
        )
        for valid in (canonical, canonical.replace(b"\n", b"\r\n")):
            self.query.write_bytes(valid)
            self.assertEqual(self.invoke(self.root, "--check"), (0, ""))
        for broken in (
            b"\xff",
            canonical[:-1],
            canonical.replace(b"\n", b"\r\n", 1),
            canonical.replace(b"500", b"501"),
        ):
            self.query.write_bytes(broken)
            status, message = self.invoke(self.root, "--check")
            self.assertEqual(status, 1)
            self.assertIn(self.query.name, message)
            self.assertEqual(self.query.read_bytes(), broken)

    def test_schema_requires_review_for_new_fields(self):
        from raggard.contracts.export import evidence_json

        @dataclass(frozen=True)
        class Unreviewed(Binding):
            extra: str

        with (
            patch("raggard.contracts.export.Binding", Unreviewed),
            self.assertRaisesRegex(ValueError, "Review Unreviewed"),
        ):
            evidence_json()

    def test_static_citation_shape(self):
        from raggard.contracts.export import evidence_json

        schema = json.loads(evidence_json())
        citation = schema["properties"]
        for record, shape in (
            (Citation, schema),
            (Binding, citation["binding"]),
            (Locator, citation["locator"]),
        ):
            keys = {f.name for f in fields(record)}
            self.assertEqual(set(shape["required"]), keys)
            self.assertEqual(set(shape["properties"]), keys)
            self.assertFalse(shape["additionalProperties"])
            for rule in shape["properties"].values():
                if rule["type"] == "string":
                    self.assertGreater(rule["maxLength"], 0)
        self.assertEqual(
            citation["binding"]["properties"]["source_id"],
            json.loads(schema_json())["properties"]["source_ids"]["items"],
        )
        for key in ("excerpt_sha256", "content_sha256"):
            rule = citation[key]
            self.assertEqual(rule["maxLength"], 71)
            self.assertRegex("sha256:" + "d" * 64, rule["pattern"])
            self.assertNotRegex("sha256:" + "D" * 64, rule["pattern"])
        time_pattern = citation["retrieved_at"]["pattern"]
        self.assertRegex("2026-12-20T12:00:00Z", time_pattern)
        self.assertRegex("2026-12-20T12:00:00.012345+00:00", time_pattern)
        self.assertNotRegex("2026-12-20T12:00:00+01:00", time_pattern)
        self.assertNotRegex("2026-12-20T12:00:00Z\n", time_pattern)
        locator = citation["locator"]["properties"]
        for field, minimum in (("line", 1), ("start_byte", 0), ("end_byte", 1)):
            self.assertEqual(locator[field]["minimum"], minimum)
            self.assertGreater(locator[field]["maximum"], minimum)
