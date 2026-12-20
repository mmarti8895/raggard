"""Independent reader for fixed synthetic UTF-8 document transfers."""

import hashlib
import json
from copy import deepcopy


def _check_notes(notes):
    if not isinstance(notes, dict) or notes.keys() != {"a/b~c"}:
        raise ValueError("Only notes can change")
    values = notes["a/b~c"]
    if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
        raise ValueError("Expected a list of strings")


def revise_notes(doc, revise):
    result = deepcopy(doc)
    result["notes"] = revise(result["notes"])
    _check_notes(result["notes"])
    return result


def replay(raw, key, grants):
    if len(raw) > 512:
        raise ValueError("Oversized synthetic document")
    if grants.get(key) != hashlib.sha256(raw).hexdigest():
        raise PermissionError("No current document grant")
    doc = json.loads(raw.decode())
    fields = {"owner", "source", "revision", "notes", "text", "span"}
    if not isinstance(doc, dict) or doc.keys() != fields:
        raise ValueError("Unexpected document fields")
    _check_notes(doc["notes"])
    if not isinstance(doc["text"], str) or not isinstance(doc["span"], list):
        raise TypeError("Invalid text or span")
    if (doc["owner"], doc["source"], doc["revision"]) != key:
        raise ValueError("Mismatched document scope")
    start, end = doc["span"]
    text = doc["text"].encode()
    if (
        type(start) is not int
        or type(end) is not int
        or not 0 <= start < end <= len(text)
    ):
        raise ValueError("Invalid byte span")
    canonical = json.dumps(
        doc, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    )
    if canonical.encode() != raw:
        raise ValueError("Noncanonical export")
    return text[start:end].decode()
