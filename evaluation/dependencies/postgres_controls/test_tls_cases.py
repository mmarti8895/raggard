"""Session and transport outcomes must be attributable to the intended checks."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from evaluation.dependencies.postgres_controls.tls_cases import tls_cases


class TLSCases(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.session = self.client.__enter__.return_value
        self.session.pgconn.ssl_in_use = True
        self.result = self.session.execute.return_value.fetchone
        self.row = (
            "160016",
            "127.0.0.1",
            "127.0.0.1",
            "rg_reader",
            "rg_reader",
            False,
            True,
            "TLSv1.3",
            "AES",
            256,
        )
        self.result.return_value = self.row
        self.failures = [
            ConnectionError("fe_sendauth: no password supplied"),
            ConnectionError(
                'server certificate for "local.invalid" does not match host name "other.invalid"'
            ),
            ConnectionError("SSL error: certificate verify failed"),
            ConnectionError(
                "pg_hba.conf rejects connection for host 127.0.0.1, no encryption"
            ),
        ]
        self.connect = MagicMock()

    def check_cases(self):
        self.connect.side_effect = [self.client, *self.failures, self.client]
        return tls_cases(self.connect, ConnectionError, "fixture")

    def test_bound_session_and_denials(self):
        receipt = self.check_cases()
        self.assertNotIn("fixture", str(receipt))
        self.assertEqual(receipt["before"], self.row)
        self.assertEqual(receipt["after"], self.row)
        self.assertEqual(
            receipt["denied"], ["missing_password", "hostname", "issuer", "plaintext"]
        )
        before, missing, name, issuer, plain, after = [
            call.kwargs for call in self.connect.call_args_list
        ]
        self.assertEqual(before, after)
        self.assertEqual(before["sslmode"], "verify-full")
        self.assertEqual(before["require_auth"], "scram-sha-256")
        self.assertEqual(before["channel_binding"], "require")
        self.assertEqual(before["password"], "fixture")
        self.assertNotIn("password", missing)
        self.assertNotIn("password", plain)
        self.assertEqual(plain["sslmode"], "disable")
        self.assertNotEqual(name["host"], before["host"])
        self.assertNotEqual(issuer["sslrootcert"], before["sslrootcert"])
        for call in self.connect.call_args_list:
            self.assertEqual(call.kwargs["hostaddr"], "127.0.0.1")
            self.assertEqual(call.kwargs["connect_timeout"], 3)
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_unrelated_failure_is_inconclusive(self):
        self.failures[2] = ConnectionError("timeout")
        with self.assertRaisesRegex(ValueError, "issuer"):
            self.check_cases()

    def test_unexpected_login_is_closed(self):
        self.failures[0] = self.client
        with self.assertRaisesRegex(ValueError, "missing_password"):
            self.check_cases()
        self.assertEqual(self.client.__exit__.call_count, 2)

    def test_both_observers_and_reconnect_must_agree(self):
        self.session.pgconn.ssl_in_use = False
        with self.assertRaises(ValueError):
            self.check_cases()
        self.session.pgconn.ssl_in_use = True
        for index, bad in enumerate(
            ["160015", "other", "other", "admin", "admin", True, False, "TLSv1", "", 64]
        ):
            row = self.row[:index] + (bad,) + self.row[index + 1 :]
            self.result.side_effect = [self.row, row]
            with self.assertRaises(ValueError):
                self.check_cases()

    def test_live_receipt_matches_fixture_and_retained_candidate(self):
        here = Path(__file__).resolve()
        root = here.parents[3] / "docs/phase0/execution"
        directory = root / "postgres-tls-43"
        report = json.loads((directory / "observations.json").read_bytes())
        prior = json.loads((root / "postgres-cancel-42/observations.json").read_bytes())
        for field in (
            "libpq",
            "postgres_sha256",
            "libpq_sha256",
            "packages",
            "implementation",
        ):
            self.assertEqual(report[field], prior["identity"][field])

        fixture = here.with_name("tls_cases.py").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(fixture).hexdigest())
        recipe = (directory / "REPORT.md").read_text(encoding="utf-8")
        harness = recipe.split("body = r'''")[1].split("'''")[0].encode()
        self.assertEqual(
            report["harness_sha256"],
            hashlib.sha256(fixture + b"\n" + harness).hexdigest(),
        )
        self.assertEqual(
            report["namespace"],
            {
                "effective_capabilities": 0,
                "gid": 989,
                "interfaces": [[1, "lo"]],
                "uid": 999,
            },
        )
        self.assertEqual(
            report["admin"],
            ["160016", "127.0.0.1", "off", "/tmp/tls43/data", "raggard"],
        )
        row = [*self.row[:8], "TLS_AES_256_GCM_SHA384", 256]
        self.assertEqual(
            report["observations"],
            {
                "before": row,
                "after": row,
                "denied": ["missing_password", "hostname", "issuer", "plaintext"],
            },
        )
        self.assertEqual(
            report["shutdown"],
            {"pidfile_absent": True, "socket_absent": True, "process_absent": True},
        )
