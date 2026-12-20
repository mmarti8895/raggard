-- Fresh local development database. The operator supplies the rg_reader group.
BEGIN;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public VERSION '0.8.7';
DO $check$
BEGIN
    IF NOT EXISTS (
        SELECT FROM pg_catalog.pg_extension
        WHERE extname = 'vector' AND extversion = '0.8.7'
          AND extnamespace = 'public'::regnamespace
    ) THEN
        RAISE EXCEPTION 'Expected pgvector 0.8.7 in public' USING ERRCODE = '55000';
    END IF;
END
$check$;
CREATE SCHEMA IF NOT EXISTS rg;
REVOKE ALL ON SCHEMA rg FROM PUBLIC;

-- A revision is immutable. Only a separately reconciled grant may make it visible.
CREATE TABLE IF NOT EXISTS rg.evidence (
    tenant_id text NOT NULL CHECK (tenant_id <> ''),
    node_id text NOT NULL CHECK (node_id <> ''),
    source_id text NOT NULL CHECK (source_id <> ''),
    revision bigint NOT NULL CHECK (revision > 0),
    locator text NOT NULL CHECK (locator <> ''),
    excerpt text NOT NULL CHECK (octet_length(excerpt) BETWEEN 1 AND 65536),
    embedding public.vector(256) NOT NULL CHECK (public.vector_norm(embedding) > 0),
    PRIMARY KEY (tenant_id, node_id, source_id, revision, locator)
);

CREATE TABLE IF NOT EXISTS rg.access (
    tenant_id text NOT NULL CHECK (tenant_id <> ''),
    node_id text NOT NULL CHECK (node_id <> ''),
    source_id text NOT NULL CHECK (source_id <> ''),
    principal name NOT NULL,
    revision bigint NOT NULL CHECK (revision > 0),
    epoch bigint NOT NULL CHECK (epoch > 0),
    observed_at timestamptz NOT NULL,
    expires_at timestamptz NOT NULL,
    revoked boolean NOT NULL DEFAULT false,
    PRIMARY KEY (tenant_id, node_id, source_id, principal),
    CHECK (expires_at > observed_at AND expires_at <= observed_at + interval '1 hour')
);

ALTER TABLE rg.access ENABLE ROW LEVEL SECURITY;
ALTER TABLE rg.access FORCE ROW LEVEL SECURITY;
ALTER TABLE rg.evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE rg.evidence FORCE ROW LEVEL SECURITY;

-- Settings only narrow access. The authenticated login must hold the current grant.
DROP POLICY IF EXISTS current_grant ON rg.access;
CREATE POLICY current_grant ON rg.access FOR SELECT TO rg_reader USING (
    principal = session_user
    AND tenant_id = current_setting('rg.tenant', true)
    AND node_id = current_setting('rg.node', true)
    AND current_setting('transaction_isolation') = 'read committed'
    AND NOT revoked
    AND observed_at <= clock_timestamp()
    AND clock_timestamp() < expires_at
);

DROP POLICY IF EXISTS authorized_revision ON rg.evidence;
CREATE POLICY authorized_revision ON rg.evidence FOR SELECT TO rg_reader USING (
    EXISTS (
        SELECT 1 FROM rg.access a
        WHERE a.tenant_id = evidence.tenant_id AND a.node_id = evidence.node_id
          AND a.source_id = evidence.source_id AND a.revision = evidence.revision
    )
);
GRANT USAGE ON SCHEMA rg TO rg_reader;
GRANT SELECT ON rg.access, rg.evidence TO rg_reader;
COMMIT;
