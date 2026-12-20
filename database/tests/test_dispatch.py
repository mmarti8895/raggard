"""Synthetic grants returned by one scoped read of the disposable database."""

import json
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from unittest import TestCase

from dispatch import release

NOW = datetime(2026, 12, 20, tzinfo=UTC)
EXPIRY = NOW + timedelta(minutes=2)


def source(name, header, line):
    digest = sha256((header + "\n" + line).encode()).hexdigest()
    start = len(header.encode()) + 1
    end = start + len(line.encode())
    path = name + ".md"

    def row(number, begin, stop, text):
        locator = json.dumps([path, digest, number, begin, stop])
        return (name, 1, 2, EXPIRY, locator, text)

    hit = {
        "source_id": name,
        "path": path,
        "source_sha256": digest,
        "line": 2,
        "start_byte": start,
        "end_byte": end,
        "text": line,
    }
    return hit, [row(1, 0, start - 1, header), row(2, start, end, line)]


class TestDispatch(TestCase):
    def setUp(self):
        self.git, self.code = source("code", "Café", "Monday.")
        self.folder, self.plan = source("plan", "Notes", "Vendredi.")
        self.hits = [self.folder, self.git]
        self.rows = self.code + self.plan[::-1]

    def read(self, hits, rows, clock=lambda: NOW):
        return release("reader", "When?", ["code", "plan"], hits, rows, clock=clock)

    def test_hit_order_independent_of_row_order(self):
        self.assertEqual(self.read(self.hits, self.rows), ["Vendredi.", "Monday."])
        self.assertEqual(self.read([], self.rows), [])

    def test_complete_grant_required_even_if_no_results(self):
        self.assertIsNone(self.read([], self.code))
        self.assertIsNone(self.read([self.git], self.code))
        self.assertIsNone(self.read([], self.rows, lambda: EXPIRY))
        self.assertIsNone(
            release("reader", "When?", ["code"], [], self.rows, clock=lambda: NOW)
        )

    def test_source_must_have_one_nonempty_passage_per_line(self):
        for header in ("", "One\nTwo"):
            _, rows = source("code", header, "Monday.")
            self.assertIsNone(self.read([], rows + self.plan))

    def test_expiry_rechecked_at_release(self):
        times = iter([NOW, EXPIRY])
        self.assertIsNone(self.read(self.hits, self.rows, lambda: next(times)))

    def test_inconsistent_snapshot(self):
        for field, value in [(1, 3), (2, 4), (3, NOW), (4, "[]"), (5, "edit")]:
            with self.subTest(field=field):
                row = list(self.rows[0])
                row[field] = value
                self.assertIsNone(self.read(self.hits, [tuple(row), *self.rows[1:]]))
        self.assertIsNone(self.read(self.hits, self.rows[1:]))
        self.assertIsNone(self.read(self.hits, self.rows + self.code))

    def test_mismatched_locator_even_on_unreturned_row(self):
        for field, value in [(0, "wrong"), (1, "0" * 64), (3, 1), (4, 2)]:
            with self.subTest(field=field):
                row = list(self.rows[0])
                locator = json.loads(row[4])
                locator[field] = value
                row[4] = json.dumps(locator)
                self.assertIsNone(self.read([], [tuple(row), *self.rows[1:]]))

    def test_stale_hit_refuses_whole_batch(self):
        for field, value in [
            ("source_id", "missing"),
            ("source_sha256", "0" * 64),
            ("path", "notes.md"),
            ("line", 4),
            ("start_byte", 5),
            ("end_byte", 12),
            ("text", "Tuesday."),
        ]:
            with self.subTest(field=field):
                self.assertIsNone(
                    self.read([self.folder, self.git | {field: value}], self.rows)
                )

    def test_query_and_hit_ceiling(self):
        self.assertIsNone(
            release("reader", "", ["code"], [], self.code, clock=lambda: NOW)
        )
        self.assertIsNone(self.read(self.hits * 2, self.rows))
