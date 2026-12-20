"""One private, serialized publisher and two read-only lab logins."""

import base64
import hashlib
import json
import struct
import sys

from dispatch import release

FIXTURE = {
    "code": ("z/README.md", "Release notes\nGitlast shipped on Monday."),
    "plan": (
        "README.md",
        "Release notes\nOrchid ships on Friday.\nOrchid uses the blue train.",
    ),
    "vehicle": ("a.md", "Vehicle.\nContact [email]"),
}


def stage(admin, item, revision):
    key, path, text, vectors = item
    assert (path, text) == (FIXTURE[key] if revision == 1 else ("a.md", "Car."))
    digest = hashlib.sha256(text.encode()).hexdigest()
    start = 0
    for line, (excerpt, packed) in enumerate(
        zip(text.split("\n"), vectors, strict=True), 1
    ):
        end = start + len(excerpt.encode())
        locator = json.dumps([path, digest, line, start, end])
        vector = struct.unpack("<256f", base64.b64decode(packed, validate=True))
        admin.execute(
            "INSERT INTO rg.evidence VALUES ('dev','notes',%s,%s,%s,%s,%s)",
            (key, revision, locator, excerpt, json.dumps(vector, allow_nan=False)),
        )
        start = end + 1


def grant(admin, principal, keys):
    for key in keys:
        admin.execute(
            """INSERT INTO rg.access VALUES ('dev','notes',%s,%s,1,1,now(),now()+interval '5 minutes',false)""",
            (key, principal),
        )


def exercise(admin, workspace, agent, scripts, scope, result):
    readers = {"workspace": workspace, "agent": agent}
    print("ready", flush=True)
    for _ in range(128):
        frame = sys.stdin.buffer.readline(32768)
        if not frame:
            return
        assert frame.endswith(b"\n")
        op, *args = json.loads(frame)
        if op == "stop":
            return
        reply: bool | list[str] | None = True
        with admin.transaction():
            if op == "publish":
                assert sorted(item[0] for item in args) == sorted(FIXTURE)
                for item in args:
                    stage(admin, item, 1)
                grant(admin, "workspace", FIXTURE)
            elif op == "agent":
                grant(admin, "agent", ("code", "plan"))
            elif op == "refresh":
                assert args[0][0] == "vehicle"
                stage(admin, args[0], 2)
                assert (
                    admin.execute(
                        scripts["refresh.sql"],
                        (2, "dev", "notes", "vehicle", "workspace", 1),
                    ).rowcount
                    == 1
                )
            elif op == "withdraw":
                (principal,) = args
                assert principal in readers
                assert (
                    admin.execute(
                        scripts["revoke.sql"], ("dev", "notes", "plan", principal, 1)
                    ).rowcount
                    == 1
                )
            else:
                assert op == "read"
                principal, query, ids, hits = args
                reader = readers[principal]
                with reader.transaction():
                    scope(reader, "dev", "notes")
                    rows = reader.execute(
                        """
                        SELECT source_id, revision, epoch, expires_at, locator, excerpt
                        FROM rg.evidence JOIN rg.access USING (tenant_id,node_id,source_id,revision)
                        WHERE source_id=ANY(%s) AND public.vector_norm(embedding)>0
                        ORDER BY source_id, locator
                    """,
                        (ids,),
                    ).fetchall()
                    reply = release(principal, query, ids, hits, rows)
        result["checks"].append(op)
        print(json.dumps(reply), flush=True)
    raise RuntimeError("Lab request budget exceeded")
