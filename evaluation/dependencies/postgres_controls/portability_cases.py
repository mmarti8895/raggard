"""Synthetic PostgreSQL checkpoint transfer into a framework-free JSON reader."""

import hashlib
import json


def _authorize(key, raw, grants):
    if raw is None or grants.get(key) != hashlib.sha256(raw).hexdigest():
        raise PermissionError("No current grant for this checkpoint")


def import_record(records, key, raw, grants):
    _authorize(key, raw, grants)
    doc = json.loads(raw)
    if doc["scope"] != list(key) or doc["id"] != key[2]:
        raise ValueError("Checkpoint scope mismatch")
    if records.setdefault(key, raw) != raw:
        raise ValueError("Conflicting checkpoint")


def read_record(records, key, grants):
    raw = records.get(key)
    _authorize(key, raw, grants)
    return json.loads(raw)


def _encode(record):
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def _export(row):
    scope = row.config["configurable"]
    return _encode(
        {
            "scope": [
                scope["thread_id"],
                scope["checkpoint_ns"],
                scope["checkpoint_id"],
            ],
            "id": row.checkpoint["id"],
            "versions": row.checkpoint["channel_versions"],
            "state": row.checkpoint["channel_values"],
            "writes": row.pending_writes,
        }
    )


def portability_cases(connect, saver_factory, empty_checkpoint):
    """Use the isolated roles and row policies established by checkpoint_cases."""
    roles = ("rg_alpha", "rg_bravo")

    def config(role, **extra):
        return {
            "configurable": {"thread_id": role, "checkpoint_ns": "handoff", **extra}
        }

    def key(role):
        return (role, "handoff", "010")

    grants = {}
    for role, spent in zip(roles, (21, 42)):
        state = {
            "approval": "waiting",
            "budget": {"limit": 100, "spent": spent, "reserved": 7},
            "evidence": {"source": role + "-guide", "revision": "v3", "bytes": [8, 24]},
        }
        versions = {"budget": "7", "evidence": "3", "approval": "2"}
        pending = role + "-proposal"
        expected = _encode(
            {
                "scope": key(role),
                "id": "010",
                "versions": versions,
                "state": state,
                "writes": [["review", "pending", pending]],
            }
        )
        grants[role] = {key(role): hashlib.sha256(expected).hexdigest()}
        with connect(role) as conn, conn.transaction():
            saver = saver_factory(conn)
            checkpoint = empty_checkpoint()
            checkpoint.update(id="010", channel_values=state, channel_versions=versions)
            saver.put(config(role), checkpoint, {}, versions)
            saver.put_writes(
                config(role, checkpoint_id="010"), [("pending", pending)], "review"
            )

    records: dict[tuple, bytes] = {}
    for role, other in zip(roles, reversed(roles)):
        with connect(role) as conn:
            saver = saver_factory(conn)
            raw = _export(saver.get_tuple(config(role, checkpoint_id="010")))
            if saver.get_tuple(config(other, checkpoint_id="010")) is not None:
                raise ValueError("Foreign checkpoint visible")
        for _ in range(2):
            import_record(records, key(role), raw, grants[role])

    observations = []
    for role in roles:
        scope = key(role)
        record = read_record(records, scope, grants[role])
        budget = record["state"]["budget"]
        observations.append(
            {
                "record": record,
                "remaining": budget["limit"] - budget["spent"] - budget["reserved"],
                "sha256": grants[role][scope],
                "bytes": len(records[scope]),
            }
        )
    return observations
