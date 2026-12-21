"""Static ledger of delivered entries for the three pinned image recipes."""

import io
import json
import tarfile
from hashlib import sha256
from pathlib import PurePosixPath


def apply(
    raw: bytes, number: int, history: list[dict], visible: dict[str, dict]
) -> None:
    additions = {}
    removed = set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for item in archive:
            name = item.name
            path = PurePosixPath(name)
            if (
                path.is_absolute()
                or ".." in path.parts
                or (not path.parts and not item.isdir())
                or str(path) != name
            ):
                raise ValueError("Unsupported layer path")
            if name in additions:
                raise ValueError("Duplicate member")
            kind = {b"0": "file", b"1": "hardlink", b"2": "symlink", b"5": "directory"}[
                item.type
            ]
            start = item.offset_data
            body = memoryview(raw)[start : start + item.size]
            entry: dict[str, object] = {
                "layer": number,
                "path": name,
                "kind": kind,
                "mode": item.mode,
                "uid": item.uid,
                "gid": item.gid,
                "target": item.linkname,
                "size": item.size,
                "sha256": sha256(body).hexdigest() if item.isfile() else None,
            }
            if path.name == "package.json" and item.isfile():
                meta = json.loads(bytes(body))
                entry["module"] = {
                    key: meta.get(key) for key in ("name", "version", "license")
                }
            if path.name.startswith(".wh."):
                target = path.name[4:]
                if (
                    target in {"", ".", "..", ".wh..opq"}
                    or not item.isfile()
                    or item.size
                ):
                    raise ValueError("Unsupported deletion marker")
                removed.add(str(path.with_name(target)))
                entry["kind"] = "whiteout"
            additions[name] = entry
    for target in removed:
        for old in list(visible):
            if old == target or old.startswith(target + "/"):
                del visible[old]
    history.extend(additions.values())
    visible.update((k, v) for k, v in additions.items() if v["kind"] != "whiteout")
