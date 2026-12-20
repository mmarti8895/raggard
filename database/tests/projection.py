"""Database unit and recovery tests. Run only through verify.ps1."""

import hashlib
import importlib
import json
import os
import resource
import runpy
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

assert os.getuid() == 999 and os.getgid() == 989 and os.getpid() == 1
for which, bound in [
    (resource.RLIMIT_FSIZE, 268435456),
    (resource.RLIMIT_CPU, 60),
    (resource.RLIMIT_AS, 1073741824),
    (resource.RLIMIT_NOFILE, 256),
    (resource.RLIMIT_NPROC, 64),
    (resource.RLIMIT_CORE, 0),
]:
    resource.setrlimit(which, (bound, bound))
scripts = json.load(sys.stdin)
index = runpy.run_path(
    str(Path("evaluation/dependencies/postgres_controls/index.py").resolve())
)
proof, ns, profile = index["verify_entry"](
    Path("/tmp/raggard-resume-02/pgdg16-namespace-index13-dev")
)
handle, guard, client = index["activate_client"](proof, ns)
psycopg = importlib.import_module("psycopg")
run = proof.base.run
run.root.mkdir(mode=0o700)
run.socket.mkdir(mode=0o700)
native = proof.combined_root
binary = native / "usr/lib/postgresql/16/bin"
env = profile.index_native_environment(proof)


def control(argv):
    subprocess.run(
        argv,
        env=env,
        timeout=15,
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


control(
    [
        binary / "initdb",
        "-D",
        run.data,
        "-L",
        native / "usr/share/postgresql/16",
        "--no-locale",
        "--encoding=UTF8",
        "--auth-local=trust",
        "--auth-host=reject",
        "--username=raggard_eval",
        "--data-checksums",
        "--no-clean",
    ]
)
options = (
    f"-c listen_addresses='' -c unix_socket_directories={run.socket} -c unix_socket_permissions=0700 "
    "-c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 "
    "-c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 "
    f"-c timezone=UTC -p {run.port}"
)
ctl = [binary / "pg_ctl", "-D", run.data]
result = {
    "client": client,
    "stops": [],
    "cluster": [],
    "checks": [],
    "migration_statements": {},
}


@contextmanager
def server():
    control(
        ctl
        + ["-l", run.root / "postgres.log", "-o", options, "-w", "-t", "10", "start"]
    )
    binding = ns.inspect_postmaster(run, native)
    pid = binding["pid"]
    try:
        result["cluster"].append(index["server_identity"](proof, ns, binding))
        yield binding
    finally:
        ns.inspect_postmaster(run, native, binding)
        control(ctl + ["-m", "fast", "-w", "-t", "10", "stop"])
        assert os.waitpid(pid, 0) == (pid, 0)
        assert not (run.data / "postmaster.pid").exists()
        assert not (run.socket / f".s.PGSQL.{run.port}").exists()
        assert not Path("/proc", str(pid)).exists()
        assert not ns.owned_processes(run, binary / "postgres")
        guard.check()
        result["stops"].append("reaped")


def connect(user=run.role, database=run.database):
    args = index["connection_options"](run)
    return psycopg.connect(
        **(args | {"user": user, "dbname": database}), autocommit=True
    )


def migrate(c):
    for name in ("001_projection.sql", "002_rank.sql"):
        cursor = c.execute(scripts[name])
        count = 1
        while cursor.nextset():
            count += 1
        result["migration_statements"][name] = count
    assert c.execute("SELECT to_regclass('rg.evidence') IS NOT NULL").fetchone() == (
        True,
    ), "projection unavailable"


def vector(i):
    return "[" + ",".join(str(int(j == i)) for j in range(256)) + "]"


def scope(c, tenant, node):
    c.execute(
        "SELECT set_config('rg.tenant',%s,true), set_config('rg.node',%s,true)",
        (tenant, node),
    )


def visible(c, tenant="red", node="engineering"):
    with c.transaction():
        scope(c, tenant, node)
        return c.execute("SELECT excerpt FROM rg.evidence ORDER BY excerpt").fetchall()


def insert(c, tenant, node, version, text, i):
    c.execute(
        "INSERT INTO rg.evidence (tenant_id,node_id,source_id,revision,locator,excerpt,embedding) VALUES (%s,%s,'guide',%s,'docs/test.md#L1',%s,%s)",
        (tenant, node, version, text, vector(i)),
    )


with server() as binding, connect() as admin:
    admin.execute(
        "CREATE ROLE rg_reader NOLOGIN; CREATE ROLE alice LOGIN IN ROLE rg_reader; CREATE ROLE bob LOGIN IN ROLE rg_reader; CREATE ROLE carol LOGIN IN ROLE rg_reader"
    )
    # The retained distribution only contains 0.8.7. A misplaced copy is
    # incompatible without installing an obsolete binary to exercise refusal.
    admin.execute(
        "CREATE SCHEMA misplaced; CREATE EXTENSION vector WITH SCHEMA misplaced VERSION '0.8.7'"
    )
    try:
        migrate(admin)
    except psycopg.errors.ObjectNotInPrerequisiteState:
        admin.execute("ROLLBACK")
    else:
        raise AssertionError("Incompatible extension accepted")
    assert admin.execute("SELECT to_regnamespace('rg')").fetchone() == (None,)
    admin.execute("ALTER EXTENSION vector SET SCHEMA public")
    result["checks"].append("incompatible extension refused")
    migrate(admin)
    migrate(admin)
    admin.execute("SELECT '[1,0]'::vector <=> '[0,1]'::vector")
    assert admin.execute(
        "SELECT extversion FROM pg_extension WHERE extname='vector'"
    ).fetchone() == ("0.8.7",)
    result["vector"] = index["backend_identity"](
        proof, ns, binding, admin.info.backend_pid
    )["vector_identity"]
    for tenant, node, login, text in [
        ("red", "engineering", "alice", "approved"),
        ("blue", "engineering", "bob", "foreign"),
        ("red", "finance", "carol", "restricted"),
    ]:
        insert(admin, tenant, node, 1, text, 0)
        admin.execute(
            """INSERT INTO rg.access (tenant_id,node_id,source_id,principal,revision,epoch,observed_at,expires_at)
                 VALUES (%s,%s,'guide',%s,1,1,now(),now()+interval '10 minutes')""",
            (tenant, node, login),
        )
    with connect("alice") as a, connect("bob") as b, connect("carol") as c:
        assert visible(a) == [("approved",)]
        assert visible(b, "blue") == [("foreign",)]
        assert visible(c, node="finance") == [("restricted",)]
        assert not visible(a, "blue") and not visible(a, node="finance")
        assert not visible(b) and not visible(c)
        assert not a.execute("SELECT * FROM rg.evidence").fetchall()
        assert (
            a.execute("""SELECT row_security_active('rg.evidence'), row_security_active('rg.access'),
           has_table_privilege('rg.access','UPDATE'),has_table_privilege('rg.evidence','INSERT'),
           rolsuper,rolbypassrls FROM pg_roles WHERE rolname=session_user""").fetchone()
            == (True, True, False, False, False, False)
        )
        result["checks"].append("tenant, node, session, reset, privileges")
        with a.transaction():
            a.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            scope(a, "red", "engineering")
            assert not a.execute("SELECT * FROM rg.evidence").fetchall()
        admin.execute(
            "UPDATE rg.access SET observed_at=now()-interval '2 hours', expires_at=now()-interval '1 hour' WHERE principal='alice'"
        )
        assert not visible(a)
        admin.execute(
            "UPDATE rg.access SET observed_at=now(), expires_at=now()+interval '10 minutes' WHERE principal='alice'"
        )
        assert visible(a) == [("approved",)]
        result["checks"].append("freshness and snapshot guard")
        params = ("red", "engineering", "guide", "alice", 1)
        assert admin.execute(scripts["refresh.sql"], (2, *params)).rowcount == 0
        with admin.transaction(force_rollback=True):
            insert(admin, "red", "engineering", 2, "replaced", 1)
            assert admin.execute(scripts["refresh.sql"], (2, *params)).rowcount == 1
            assert visible(a) == [("approved",)]
        assert visible(a) == [("approved",)]
        with admin.transaction():
            insert(admin, "red", "engineering", 2, "replaced", 1)
            assert admin.execute(scripts["refresh.sql"], (2, *params)).rowcount == 1
        assert admin.execute(scripts["refresh.sql"], (1, *params)).rowcount == 0
        assert admin.execute(scripts["refresh.sql"], (1, *params[:4], 2)).rowcount == 0
        assert visible(a) == [("replaced",)]
        with a.transaction():
            scope(a, "red", "engineering")
            ranked = a.execute(
                "SELECT * FROM rg.rank('red','engineering',%s,1)", (vector(1),)
            ).fetchall()
            assert ranked == [
                (
                    "guide",
                    2,
                    "docs/test.md#L1",
                    "replaced",
                    hashlib.sha256(b"replaced").hexdigest(),
                    0.0,
                )
            ]
            assert not a.execute(
                "SELECT * FROM rg.rank('blue','engineering',%s,1)", (vector(0),)
            ).fetchall()
            assert not a.execute(
                "SELECT * FROM rg.rank('red','finance',%s,1)", (vector(0),)
            ).fetchall()
            # Even with an exact vector match in a hidden revision, only the
            # permitted result may consume the one available slot.
            assert a.execute(
                "SELECT excerpt, distance FROM rg.rank('red','engineering',%s,1)",
                (vector(0),),
            ).fetchall() == [("replaced", 1.0)]
            for bad in (vector(256), "[1,0]", None):
                assert not a.execute(
                    "SELECT * FROM rg.rank('red','engineering',%s,1)", (bad,)
                ).fetchall()
            for count in (0, 65, None):
                assert not a.execute(
                    "SELECT * FROM rg.rank('red','engineering',%s,%s::integer)",
                    (vector(1), count),
                ).fetchall()
        result["checks"].append("atomic refresh, replay, provenance and rank limits")
        admin.execute(scripts["002_rollback.sql"])
        assert admin.execute("SELECT to_regproc('rg.rank')").fetchone() == (None,)
        assert visible(a) == [("replaced",)]
        migrate(admin)
        assert visible(a) == [("replaced",)]
        result["checks"].append("rollback and reapply")
        with admin.cursor().copy(
            "COPY rg.evidence TO STDOUT (FORMAT BINARY)"
        ) as output:
            snapshot = b"".join(output)
        with a.transaction():
            scope(a, "red", "engineering")
            assert a.execute("SELECT excerpt FROM rg.evidence").fetchall() == [
                ("replaced",)
            ]
            assert admin.execute(scripts["revoke.sql"], (*params[:4], 2)).rowcount == 1
            assert not a.execute("SELECT excerpt FROM rg.evidence").fetchall()
            assert not a.execute(
                "SELECT * FROM rg.rank('red','engineering',%s,1)", (vector(1),)
            ).fetchall()
        assert admin.execute(scripts["revoke.sql"], (*params[:4], 2)).rowcount == 0
        insert(admin, "red", "engineering", 3, "withdrawn", 2)
        assert admin.execute(scripts["refresh.sql"], (3, *params[:4], 3)).rowcount == 0
        assert not visible(a)
        assert visible(b, "blue") == [("foreign",)]
        result["checks"].append("revocation and stale replay")

with server(), connect() as admin:
    with connect("alice") as a, connect("bob") as b:
        assert not visible(a) and visible(b, "blue") == [("foreign",)]
    admin.execute("CREATE DATABASE restored")
    with connect(database="restored") as restored:
        migrate(restored)
        with restored.cursor().copy(
            "COPY rg.evidence FROM STDIN (FORMAT BINARY)"
        ) as output:
            output.write(snapshot)
        with connect("alice", "restored") as aa, connect("bob", "restored") as bb:
            assert not visible(aa) and not visible(bb, "blue")
            with (
                admin.cursor().copy(
                    "COPY rg.access TO STDOUT (FORMAT BINARY)"
                ) as current,
                restored.cursor().copy(
                    "COPY rg.access FROM STDIN (FORMAT BINARY)"
                ) as dest,
            ):
                for block in current:
                    dest.write(block)
            assert not visible(aa) and visible(bb, "blue") == [("foreign",)]
            result["backup_sha256"] = hashlib.sha256(snapshot).hexdigest()
            result["checks"].append(
                "restart, restore denied until current policy, revocation preserved"
            )
print(json.dumps(result))
