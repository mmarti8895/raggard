"""Syntax navigation over Python source text without importing it."""

import io
import json
import runpy
import unittest
from unittest.mock import patch

from agents import python_symbols


class PythonSymbolsTests(unittest.TestCase):
    def test_roles_exclude_decoys_and_do_not_execute_code(self) -> None:
        text = """\
raise RuntimeError("source must never execute")
# target()
message = 'target'
from nowhere import target
class target: pass
async def target(target):
    obj.target()
    obj.target = target
    target()
def wrapper(target=target):
    target = 1
    callback = target
    (target)()
    return target(target)
"""
        lookup = python_symbols.match_lines
        self.assertEqual(lookup(text, "target", "definition"), [5, 6])
        self.assertEqual(lookup(text, "target", "call"), [9, 13, 14])
        self.assertEqual(lookup(text, "target", "reference"), [8, 10, 12, 14])
        self.assertEqual(lookup(text, "targeted", "reference"), [])

    def test_exact_original_spelling_bom_crlf_and_name_line(self) -> None:
        text = (
            "\ufeff@decorator\r\nasync def \\\r\n    café():\r\n"
            "    return café\r\ndef cafe\u0301(): pass\r\n"
            "é = café(); cafe\u0301()\r\n"
        )
        lookup = python_symbols.match_lines
        self.assertEqual(lookup(text, "café", "definition"), [3])
        self.assertEqual(lookup(text, "café", "call"), [6])
        self.assertEqual(lookup(text, "cafe\u0301", "definition"), [5])
        self.assertEqual(lookup(text, "café", "reference"), [4])
        self.assertEqual(lookup(text, "CAFÉ", "definition"), [])

    def test_invalid_requests_and_invalid_python(self) -> None:
        with self.assertRaises(ValueError):
            python_symbols.match_lines("target", "target", "unknown")
        for symbol in ("import", "obj.target"):
            with self.assertRaises(ValueError):
                python_symbols.match_lines("pass", symbol, "call")
        with self.assertRaises(SyntaxError):
            python_symbols.match_lines("target()\nif :", "target", "call")

    def test_stdin_groups_files_in_order_and_limits_distinct_lines(self) -> None:
        request = {
            "query": "é",
            "navigation": "call",
            "files": [
                {"extension": ".py", "text": "é(é())\nif v:\n    é()\né()\né()\né()"},
                {"extension": ".py", "text": "obj.é()"},
            ],
        }
        payload = json.dumps(request, ensure_ascii=False).encode("utf-8")
        stdin = io.TextIOWrapper(io.BytesIO(payload))
        stdout = io.StringIO()
        with patch("sys.stdin", stdin), patch("sys.stdout", stdout):
            runpy.run_path(python_symbols.__file__, run_name="__main__")
        self.assertEqual(json.loads(stdout.getvalue()), [[1, 3, 4, 5], []])
