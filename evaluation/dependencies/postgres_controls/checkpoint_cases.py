"""Observe checkpoint recovery across private connections in a disposable cluster."""


def checkpoint_cases(connect, saver_factory, empty_checkpoint):
    roles = ("rg_alpha", "rg_bravo")
    tables = ("checkpoints", "checkpoint_blobs", "checkpoint_writes")

    def require(condition):
        if not condition:
            raise ValueError("checkpoint recovery mismatch")

    def backend(conn, role):
        row = conn.execute(
            "SELECT pg_backend_pid() AS pid, current_user AS identity, ARRAY["
            "row_security_active('public.checkpoints'), "
            "row_security_active('public.checkpoint_blobs'), "
            "row_security_active('public.checkpoint_writes')] AS active"
        ).fetchone()
        require(type(row["pid"]) is int and row["pid"] > 0)
        require(row["identity"] == role and row["active"] == [True] * 3)
        return row["pid"]

    def config(role, **extra):
        return {"configurable": {"thread_id": role, "checkpoint_ns": "scope", **extra}}

    def verify(result, role, version):
        require(result is not None)
        require(result.config == config(role, checkpoint_id=version))
        require(result.checkpoint["id"] == version)
        require(
            result.checkpoint["channel_values"]
            == {"inline": role, "blob": [role, version]}
        )
        require(
            result.checkpoint["channel_versions"]
            == {"inline": version, "blob": version}
        )
        require(result.pending_writes == [("task", "pending", role + version)])

    with connect(None) as admin:
        saver_factory(admin).setup()
        for role in roles:
            admin.execute(f"CREATE ROLE {role} LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS")
        for table in tables:
            admin.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
            admin.execute(f"ALTER TABLE public.{table} FORCE ROW LEVEL SECURITY")
            admin.execute(
                f"CREATE POLICY own_thread ON public.{table} "
                "USING (thread_id = current_user::text) WITH CHECK (thread_id = current_user::text)"
            )
            admin.execute(
                f"GRANT SELECT, INSERT, UPDATE ON public.{table} TO rg_alpha, rg_bravo"
            )

    writers = {}
    for role in roles:
        with connect(role) as conn:
            writers[role] = backend(conn, role)
            saver = saver_factory(conn)
            for version, rollback in (("001", False), ("002", True)):
                with conn.transaction(force_rollback=rollback):
                    checkpoint = empty_checkpoint()
                    versions = {"inline": version, "blob": version}
                    checkpoint.update(
                        id=version,
                        channel_values={"inline": role, "blob": [role, version]},
                        channel_versions=versions,
                    )
                    saver.put(config(role), checkpoint, {}, versions)
                    exact = config(role, checkpoint_id=version)
                    saver.put_writes(exact, [("pending", role + version)], "task")
                    if rollback:
                        verify(saver.get_tuple(exact), role, version)

    observations = []
    for role, other in zip(roles, reversed(roles)):
        with connect(role) as conn:
            reader = backend(conn, role)
            require(reader != writers[role])
            saver = saver_factory(conn)
            verify(saver.get_tuple(config(role)), role, "001")
            verify(saver.get_tuple(config(role, checkpoint_id="001")), role, "001")
            require(saver.get_tuple(config(role, checkpoint_id="002")) is None)
            require(saver.get_tuple(config(other, checkpoint_id="001")) is None)
            counts = [
                conn.execute(
                    f"SELECT count(*) AS total FROM public.{table} WHERE thread_id = %s",
                    (owner,),
                ).fetchone()["total"]
                for owner in (role, other)
                for table in tables
            ]
            require(counts == [1, 1, 1, 0, 0, 0])
            observations.append(
                {
                    "role": role,
                    "writer_pid": writers[role],
                    "reader_pid": reader,
                    "checkpoint_id": "001",
                    "counts": counts[:3],
                    "foreign_counts": counts[3:],
                }
            )
    return observations
