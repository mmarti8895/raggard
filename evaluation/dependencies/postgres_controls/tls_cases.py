"""Bounded login and TLS controls for the disposable TLS-43 fixture only."""


def tls_cases(connect, operational_error, password):
    options = {
        "hostaddr": "127.0.0.1",
        "host": "local.invalid",
        "port": 55443,
        "user": "rg_reader",
        "dbname": "postgres",
        "connect_timeout": 3,
        "passfile": "/tmp/tls43/absent",
        "gssencmode": "disable",
        "sslmode": "verify-full",
        "sslrootcert": "/tmp/tls43/server.crt",
        "require_auth": "scram-sha-256",
        "channel_binding": "require",
    }

    def authenticated():
        with connect(**options, password=password) as conn:
            row = conn.execute(
                "SELECT current_setting('server_version_num'), host(inet_client_addr()), "
                "host(inet_server_addr()), session_user, current_user, "
                "current_setting('is_superuser')::boolean, ssl, version, cipher, bits "
                "FROM pg_stat_ssl WHERE pid = pg_backend_pid()"
            ).fetchone()
            if (
                not conn.pgconn.ssl_in_use
                or row[:7]
                != (
                    "160016",
                    "127.0.0.1",
                    "127.0.0.1",
                    "rg_reader",
                    "rg_reader",
                    False,
                    True,
                )
                or row[7] not in ("TLSv1.2", "TLSv1.3")
                or not row[8]
                or row[9] < 128
            ):
                raise ValueError("Session identity or TLS mismatch")
            return row

    before = authenticated()
    denied = []
    for case, changes, expected in (
        ("missing_password", {}, "no password supplied"),
        (
            "hostname",
            {"host": "other.invalid"},
            'does not match host name "other.invalid"',
        ),
        (
            "issuer",
            {"sslrootcert": "/tmp/tls43/untrusted.crt"},
            "certificate verify failed",
        ),
        (
            "plaintext",
            {"sslmode": "disable", "channel_binding": "disable"},
            "pg_hba.conf rejects connection",
        ),
    ):
        try:
            connection = connect(**(options | changes))
        except operational_error as error:
            if expected not in str(error):
                raise ValueError(f"Inconclusive denial: {case}") from None
            denied.append(case)
        else:
            with connection:
                raise ValueError(f"Unexpected access: {case}")
    return {"before": before, "denied": denied, "after": authenticated()}
