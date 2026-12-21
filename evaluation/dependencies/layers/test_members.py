import io
import tarfile
import unittest

import members


def layer(*entries):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name, body in entries:
            entry = tarfile.TarInfo(name)
            entry.size = len(body)
            archive.addfile(entry, io.BytesIO(body))
    return data.getvalue()


class MemberTests(unittest.TestCase):
    def test_lower_files_remain_in_inventory_when_hidden(self):
        history: list[dict] = []
        visible: dict[str, dict] = {}
        members.apply(
            layer(
                ("tmp/source/LICENSE", b"old"),
                ("tmp/sources/a", b"other"),
                ("bin/tool", b"v1"),
            ),
            1,
            history,
            visible,
        )
        members.apply(
            layer(
                ("tmp/source/new", b"new"), ("tmp/.wh.source", b""), ("bin/tool", b"v2")
            ),
            2,
            history,
            visible,
        )
        self.assertEqual(set(visible), {"tmp/source/new", "tmp/sources/a", "bin/tool"})
        self.assertEqual(visible["bin/tool"]["layer"], 2)
        self.assertEqual(len(history), 6)
        self.assertEqual(history[0]["path"], "tmp/source/LICENSE")
        self.assertNotEqual(history[2]["sha256"], visible["bin/tool"]["sha256"])

    def test_unknown_shapes_fail_closed(self):
        for name in (
            "../escape",
            "/root",
            "tmp/.wh..wh..opq",
            "tmp/.wh.",
            "a/../b",
            "a//b",
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                members.apply(layer((name, b"")), 1, [], {})
        with self.assertRaises(ValueError):
            members.apply(layer(("x", b"a"), ("x", b"b")), 1, [], {})

    def test_module_identity_comes_from_payload(self):
        history: list[dict] = []
        members.apply(
            layer(
                ("lib/package.json", b'{"name":"demo","version":"1","license":"MIT"}')
            ),
            1,
            history,
            {},
        )
        self.assertEqual(
            history[0]["module"], {"name": "demo", "version": "1", "license": "MIT"}
        )

    def test_root_directory_metadata_does_not_allow_root_file(self):
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode="w") as archive:
            entry = tarfile.TarInfo(".")
            entry.type = tarfile.DIRTYPE
            archive.addfile(entry)
        visible: dict[str, dict] = {}
        members.apply(data.getvalue(), 1, [], visible)
        self.assertEqual(visible["."]["kind"], "directory")
        with self.assertRaises(ValueError):
            members.apply(layer((".", b"bad")), 2, [], visible)
