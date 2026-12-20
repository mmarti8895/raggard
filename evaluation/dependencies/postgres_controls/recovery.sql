-- Disposable migration target. Only the test controller writes these tables.
CREATE ROLE rg_alpha LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS;
CREATE ROLE rg_bravo LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS;

CREATE TABLE access_state (
    owner_name text PRIMARY KEY,
    expected_digest text NOT NULL,
    active boolean NOT NULL DEFAULT true,
    reviewer text NOT NULL CHECK (reviewer <> owner_name),
    revision integer NOT NULL,
    expires integer NOT NULL
);
CREATE TABLE saved (
    owner_name text REFERENCES access_state,
    scope text CHECK (scope = 'handoff'),
    checkpoint text CHECK (checkpoint = '010'),
    payload bytea NOT NULL,
    digest text GENERATED ALWAYS AS (encode(sha256(payload), 'hex')) STORED,
    PRIMARY KEY (owner_name, scope, checkpoint),
    UNIQUE (owner_name, digest),
    CHECK ((convert_from(payload, 'UTF8')::jsonb -> 'scope')
           IS NOT DISTINCT FROM jsonb_build_array(owner_name, scope, checkpoint)),
    CHECK ((convert_from(payload, 'UTF8')::jsonb ->> 'id') IS NOT DISTINCT FROM checkpoint)
);
ALTER TABLE access_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_grant ON access_state FOR SELECT USING (owner_name = current_user);
CREATE POLICY own_payload ON saved FOR SELECT USING (
    owner_name = current_user AND EXISTS (
        SELECT FROM access_state a WHERE a.owner_name = saved.owner_name
        AND a.active AND a.expected_digest = saved.digest
    )
);
GRANT SELECT ON access_state, saved TO rg_alpha, rg_bravo;

CREATE TABLE decision (
    owner_name text PRIMARY KEY,
    digest text NOT NULL,
    reviewer text NOT NULL,
    revision integer NOT NULL,
    verdict text NOT NULL CHECK (verdict IN ('approve','deny')),
    FOREIGN KEY (owner_name, digest) REFERENCES saved (owner_name, digest)
);
CREATE TABLE job (
    owner_name text PRIMARY KEY REFERENCES decision,
    state text NOT NULL CHECK (state IN ('ready','running','complete','cancelled')),
    worker text,
    fence integer NOT NULL DEFAULT 0,
    until_tick integer
);
CREATE TABLE publication (
    owner_name text PRIMARY KEY REFERENCES job,
    fence integer NOT NULL,
    digest text NOT NULL,
    FOREIGN KEY (owner_name, digest) REFERENCES saved (owner_name, digest)
);

-- Fixture ticks are supplied by the trusted harness. No wall clock or sleeps.
CREATE FUNCTION decide(subject text, actor text, expected text, rev integer, choice text, tick integer)
RETURNS integer LANGUAGE sql AS $$
    WITH allowed AS (
        SELECT * FROM access_state
        WHERE owner_name = subject AND reviewer = actor AND active
          AND revision = rev AND expected_digest = expected AND tick < expires
        FOR UPDATE
    ), accepted AS (
        INSERT INTO decision
        SELECT owner_name, expected, reviewer, revision, choice FROM allowed
        ON CONFLICT DO NOTHING RETURNING *
    ), queued AS (
        INSERT INTO job (owner_name, state)
        SELECT owner_name, 'ready' FROM accepted WHERE verdict = 'approve'
    )
    SELECT count(*)::integer FROM (
        SELECT * FROM accepted
        UNION ALL
        SELECT d.* FROM decision d JOIN allowed a USING (owner_name, reviewer, revision)
        WHERE d.digest = expected AND d.verdict = choice
    ) receipt
$$;

CREATE FUNCTION claim_job(subject text, claimant text, tick integer)
RETURNS integer LANGUAGE sql AS $$
    WITH permitted AS (
        SELECT a.owner_name FROM access_state a JOIN decision d USING (owner_name, reviewer, revision)
        WHERE a.owner_name = subject AND a.active AND a.expected_digest = d.digest
          AND tick < a.expires AND d.verdict = 'approve'
        FOR UPDATE OF a
    )
    UPDATE job SET worker = claimant, fence = fence + 1, state = 'running', until_tick = tick + 5
    FROM permitted p WHERE job.owner_name = p.owner_name
      AND (state = 'ready' OR (state = 'running' AND until_tick <= tick))
    RETURNING fence
$$;

CREATE FUNCTION publish_job(subject text, claimant text, token integer, tick integer)
RETURNS integer LANGUAGE sql AS $$
    WITH permitted AS (
        SELECT a.owner_name, d.digest FROM access_state a JOIN decision d USING (owner_name, reviewer, revision)
        WHERE a.owner_name = subject AND a.active AND a.expected_digest = d.digest
          AND tick < a.expires AND d.verdict = 'approve'
        FOR UPDATE OF a
    ), completed AS (
        UPDATE job SET state = 'complete'
        FROM permitted p WHERE job.owner_name = p.owner_name AND worker = claimant
          AND state = 'running' AND tick < until_tick AND fence = token
        RETURNING job.owner_name, fence, p.digest
    ), published AS (
        INSERT INTO publication SELECT * FROM completed RETURNING owner_name
    )
    SELECT count(*)::integer FROM published
$$;

REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC;
