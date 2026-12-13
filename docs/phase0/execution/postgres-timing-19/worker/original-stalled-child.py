def stalled_child(socket_directory: Path, managed: bool, inputs: ProfileInputs) -> int:
    verified = verify_profile(inputs)
    socket_directory = socket_directory.resolve()
    if not socket_directory.is_relative_to(Path("/tmp/raggard-resume-05/pg-lab")):
        raise ValueError("Silent peer must use the owned synthetic pg-lab root")
    libpq_handle = activate_profile(verified)
    import psycopg
    from psycopg_pool import AsyncConnectionPool

    loaded = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})
    check_client_identity(PROFILES[inputs.profile],
                          {name: importlib.metadata.version(name) for name in ("psycopg", "psycopg-pool")},
                          psycopg.pq.version(), psycopg.pq.__impl__, loaded,
                          inputs.native_root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16")
    socket_directory.mkdir(mode=0o700)
    listener = socket.socket(socket.AF_UNIX)
    listener.bind(str(socket_directory / ".s.PGSQL.55434"))
    listener.listen(1)
    listener.settimeout(3)
    connected, stopped = threading.Event(), threading.Event()

    def emit(event: str, **extra):
        print(json.dumps({"event": event, **extra}), flush=True)

    def peer():
        try:
            conn, _ = listener.accept()
            with conn:
                conn.settimeout(3)
                packet = conn.recv(8, socket.MSG_WAITALL)
                if len(packet) != 8:
                    raise RuntimeError("Incomplete startup packet")
                emit("accepted_startup", first_eight_bytes=packet.hex())
                connected.set()
                stopped.wait(12)
        except Exception as exc:
            emit("peer_error", exception=type(exc).__name__, message=str(exc))

    thread = threading.Thread(target=peer, daemon=True)
    thread.start()

    async def main():
        pool = AsyncConnectionPool(f"host={socket_directory} port=55434 dbname=synthetic user=synthetic connect_timeout=10 password=raggard-synthetic-only",
                                   open=False, min_size=1, max_size=1, num_workers=1,
                                   reconnect_timeout=1, name="rgpg05-stalled")
        await pool.open()
        async def accepted():
            return connected.is_set()
        await wait_until(accepted, "Silent peer did not accept startup")
        emit("main_error")

        def snapshot():
            emit("cancellation_snapshot", workers=[
                {"name": task.get_name(), "cancelling": task.cancelling(), "done": task.done()}
                for task in asyncio.all_tasks() if task.get_name().startswith("rgpg05-stalled")
            ])
        asyncio.get_running_loop().call_later(0.2, snapshot)
        try:
            raise RuntimeError("synthetic startup failure")
        finally:
            if managed:
                await pool.close(timeout=0.5)
                emit("explicit_close")
    try:
        asyncio.run(main())
    except RuntimeError as exc:
        if str(exc) != "synthetic startup failure":
            raise
        emit("error_propagated")
        return 0
    finally:
        stopped.set()
        listener.close()
        thread.join(timeout=1)
    return 2
