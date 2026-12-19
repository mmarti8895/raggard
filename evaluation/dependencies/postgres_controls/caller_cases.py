"""Evaluate synthetic caller grants in the disposable Roles-38 pool."""


async def scoped_read(pool, grants, principal, tenant, *, rollback=False):
    key = (principal, tenant)
    roles = {
        ("reader-a", "alpha"): ("SET LOCAL ROLE rg_a", "rg_a"),
        ("reader-b", "bravo"): ("SET LOCAL ROLE rg_b", "rg_b"),
    }
    revision = grants.get(key)

    def authorize():
        if key not in roles or revision is None or grants.get(key) is not revision:
            raise PermissionError("scope denied")

    authorize()
    statement, role = roles[key]
    async with pool.connection() as conn:
        authorize()
        async with conn.transaction(force_rollback=rollback):
            authorize()
            await conn.execute(statement, prepare=False)
            authorize()
            cursor = await conn.execute(
                "SELECT pg_backend_pid(), session_user, current_user, "
                "row_security_active('public.rg_rows'), "
                "ARRAY(SELECT value FROM public.rg_rows WHERE owner = %s)",
                (role,),
                prepare=False,
            )
            row = await cursor.fetchone()
    authorize()
    if (
        not row
        or type(row[0]) is not int
        or row[0] <= 0
        or row[1:] != ("rg_pool", role, True, [tenant])
    ):
        raise ValueError("scope mismatch")
    return row
