"""Observe tenant visibility on one pooled backend in a disposable cluster."""


async def role_cases(dsn, connect, pool_factory):
    async with await connect(dsn, autocommit=True) as admin:
        for sql in (
            "CREATE ROLE rg_pool LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS",
            "CREATE ROLE rg_a NOLOGIN",
            "CREATE ROLE rg_b NOLOGIN",
            "GRANT rg_a, rg_b TO rg_pool WITH INHERIT FALSE",
            "CREATE TABLE public.rg_rows (owner name PRIMARY KEY, value text NOT NULL)",
            "INSERT INTO public.rg_rows VALUES ('rg_a', 'alpha'), ('rg_b', 'bravo')",
            "ALTER TABLE public.rg_rows ENABLE ROW LEVEL SECURITY",
            "ALTER TABLE public.rg_rows FORCE ROW LEVEL SECURITY",
            "CREATE POLICY own_rows ON public.rg_rows FOR SELECT USING (owner = current_user)",
            "GRANT SELECT ON public.rg_rows TO rg_pool, rg_a, rg_b",
        ):
            await admin.execute(sql, prepare=False)

    pool = pool_factory(
        dsn,
        open=False,
        min_size=1,
        max_size=1,
        num_workers=1,
        timeout=3,
        reconnect_timeout=3,
        kwargs={"user": "rg_pool", "autocommit": True, "prepare_threshold": None},
    )
    rows = []
    try:
        await pool.open(wait=True, timeout=3)
        for statement, rollback in (
            (None, False),
            ("SET LOCAL ROLE rg_a", False),
            (None, False),
            ("SET LOCAL ROLE rg_b", True),
            (None, False),
        ):
            async with (
                pool.connection() as conn,
                conn.transaction(force_rollback=rollback),
            ):
                if statement:
                    await conn.execute(statement, prepare=False)
                cursor = await conn.execute(
                    "SELECT pg_backend_pid(), session_user, current_user, "
                    "row_security_active('public.rg_rows'), "
                    "ARRAY(SELECT value FROM public.rg_rows ORDER BY value)",
                    prepare=False,
                )
                rows.append(await cursor.fetchone())
    finally:
        await pool.close(timeout=3)

    pid = rows[0][0] if rows[0] else None
    if type(pid) is not int or pid <= 0:
        raise ValueError("role isolation mismatch")
    empty: tuple[int, str, str, bool, list[str]] = (pid, "rg_pool", "rg_pool", True, [])
    if rows != [
        empty,
        (pid, "rg_pool", "rg_a", True, ["alpha"]),
        empty,
        (pid, "rg_pool", "rg_b", True, ["bravo"]),
        empty,
    ]:
        raise ValueError("role isolation mismatch")
    return rows
