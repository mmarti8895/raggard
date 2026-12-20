"""Check the two private Phase 0 schema artifacts from the repository root."""

import argparse
import json
import sys
from dataclasses import fields
from pathlib import Path

from .evidence import Binding, Citation, Locator
from .query import MAX_BYTES, schema_json

# The local worker accepts 100,000 characters at up to four UTF-8 bytes each.
MAX_SOURCE_BYTES = 400_000


def evidence_json() -> str:
    """Static citation shape only. Current authority and content require disclose."""
    query = json.loads(schema_json())
    label = {"type": "string", "maxLength": MAX_BYTES, "pattern": r"\S"}
    digest = {"type": "string", "maxLength": 71, "pattern": r"^sha256:[0-9a-f]{64}$"}
    positive = {"type": "integer", "minimum": 1, "maximum": MAX_SOURCE_BYTES}

    def record(model: type, **properties: object) -> dict:
        names = [f.name for f in fields(model)]
        if set(names) != properties.keys():
            raise ValueError(f"Review {model.__name__} schema fields")
        return {
            "type": "object",
            "properties": properties,
            "additionalProperties": False,
            "required": names,
        }

    binding = record(
        Binding,
        tenant_id=label,
        principal_id=label,
        context_version=label,
        source_id=query["properties"]["source_ids"]["items"],
        source_version=label,
        acl_revision=label,
        policy_revision=label,
        classification=label,
    )
    locator = record(
        Locator,
        path=label,
        line=positive,
        start_byte={"type": "integer", "minimum": 0, "maximum": MAX_SOURCE_BYTES - 1},
        end_byte=positive,
    )
    citation = record(
        Citation,
        id=label,
        binding=binding,
        locator=locator,
        content_sha256=digest,
        excerpt_sha256=digest,
        retrieved_at={
            "type": "string",
            "format": "date-time",
            "maxLength": 32,
            "pattern": r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|\+00:00)(?![\s\S])",
        },
    )
    return (
        json.dumps({"$schema": query["$schema"], **citation}, indent=2, sort_keys=True)
        + "\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    status = 0
    for name, generate in (("query", schema_json), ("evidence", evidence_json)):
        path = Path.cwd() / f"docs/contracts/local-{name}.schema.json"
        expected = generate().encode()
        try:
            actual = path.read_bytes()
        except OSError:
            print(f"{path.name} missing or unreadable", file=sys.stderr)
            status = 1
            continue
        if actual not in (expected, expected.replace(b"\n", b"\r\n")):
            print(f"{path.name} differs from generated schema", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
