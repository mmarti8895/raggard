"""Behavior of the disposable lab's publisher, permission checks and shutdown."""

import base64
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

import lab
from session import FIXTURE, exercise


def item(name, text):
    vector = base64.b64encode(b"\0" * 1024).decode()
    return [name, FIXTURE[name][0], text, [vector] * len(text.splitlines())]


class SessionTest(unittest.TestCase):
    def setUp(self):
        self.admin = MagicMock()
        self.admin.execute.return_value.rowcount = 1
        self.workspace = MagicMock()
        self.agent = MagicMock()
        self.scope = MagicMock()
        self.result: dict[str, list[str]] = {"checks": []}

    def exchange(self, *requests):
        wire = "".join(json.dumps(r) + "\n" for r in requests)
        out = io.StringIO()
        scripts = {"refresh.sql": "refresh", "revoke.sql": "revoke"}
        with (
            patch("sys.stdin", io.TextIOWrapper(io.BytesIO(wire.encode()))),
            redirect_stdout(out),
        ):
            exercise(
                self.admin, self.workspace, self.agent, scripts, self.scope, self.result
            )
        ready, *answers = out.getvalue().splitlines()
        self.assertEqual(ready, "ready")
        return [json.loads(x) for x in answers]

    def test_publication_refresh_and_revocation_are_distinct(self):
        records = [item(k, v[1]) for k, v in FIXTURE.items()]
        self.assertEqual(
            self.exchange(
                ["publish", *records],
                ["agent"],
                ["refresh", item("vehicle", "Car.")],
                ["withdraw", "workspace"],
                ["stop"],
                ["agent"],
            ),
            [True] * 4,
        )
        self.assertEqual(
            self.result["checks"], ["publish", "agent", "refresh", "withdraw"]
        )
        calls = self.admin.execute.call_args_list
        grants = [
            call.args[1] for call in calls if "INSERT INTO rg.access" in call.args[0]
        ]
        self.assertEqual(
            grants,
            [
                ("code", "workspace"),
                ("plan", "workspace"),
                ("vehicle", "workspace"),
                ("code", "agent"),
                ("plan", "agent"),
            ],
        )
        self.assertEqual(
            calls[-2].args, ("refresh", (2, "dev", "notes", "vehicle", "workspace", 1))
        )
        self.assertEqual(
            calls[-1].args, ("revoke", ("dev", "notes", "plan", "workspace", 1))
        )

    def test_missing_grant_denies_even_an_empty_result(self):
        self.agent.execute.return_value.fetchall.return_value = []
        self.assertEqual(
            self.exchange(["read", "agent", "Friday", ["plan"], []]), [None]
        )
        self.scope.assert_called_once_with(self.agent, "dev", "notes")
        self.workspace.execute.assert_not_called()
        self.admin.execute.assert_not_called()

    def test_reject_incomplete_or_unreviewed_content(self):
        for key, text in [("plan", "Car."), ("vehicle", "unapproved")]:
            with self.assertRaises(AssertionError):
                self.exchange(["refresh", item(key, text)])
        with self.assertRaises(AssertionError):
            self.exchange(["publish", item("plan", FIXTURE["plan"][1])])
        self.admin.execute.assert_not_called()

    def test_lost_epoch_is_not_acknowledged(self):
        self.admin.execute.return_value.rowcount = 0
        with self.assertRaises(AssertionError):
            self.exchange(["withdraw", "agent"])
        self.assertFalse(self.result["checks"])

    def test_finite_request_budget(self):
        with self.assertRaisesRegex(RuntimeError, "budget"):
            self.exchange(*([["read", "agent", "test", ["plan"], []]] * 128))
        self.assertEqual(len(self.result["checks"]), 128)

    def test_stage_only_required_sources_in_private_directory(self):
        with TemporaryDirectory() as tmp, patch("lab.subprocess.run") as run:
            root = Path(tmp)
            lab.launch(
                {
                    "lab": root,
                    "identity": "# preflight\n",
                    "cmd": ["isolated"],
                    "lf": Path.read_bytes,
                }
            )
            self.assertEqual(
                {p.name for p in root.rglob("*.py")},
                {"dispatch.py", "session.py", "query.py", "evidence.py", "handoff.py"},
            )
            self.assertEqual(
                run.call_args.kwargs, {"cwd": root, "timeout": 180, "check": True}
            )
            self.assertEqual(run.call_args.args[0][:2], ["isolated", "-c"])
            self.assertTrue(run.call_args.args[0][2].startswith("# preflight\n"))
