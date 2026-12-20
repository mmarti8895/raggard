ALTER TABLE migrated
    ADD COLUMN source_version text NOT NULL DEFAULT 'langgraph/1.2.25',
    ADD COLUMN target_version text NOT NULL CHECK (target_version = 'lightweight/1'),
    ADD COLUMN seal text NOT NULL,
    ADD COLUMN revision integer NOT NULL,
    ADD COLUMN pin text NOT NULL,
    ADD UNIQUE (owner_name, revision, pin);

ALTER TABLE decision ADD FOREIGN KEY (owner_name, revision, digest)
    REFERENCES migrated (owner_name, revision, pin);
GRANT SELECT ON fixture_clock TO rg_alpha, rg_bravo;
CREATE POLICY current_transfer ON saved AS RESTRICTIVE FOR SELECT USING (
    EXISTS (SELECT FROM migrated m JOIN access_state a USING (owner_name, revision)
        CROSS JOIN fixture_clock f WHERE m.owner_name = saved.owner_name
        AND m.pin = saved.digest AND a.reviewer = 'rg_review' AND f.tick < a.expires)
);

CREATE FUNCTION thread_seal(subject text) RETURNS text LANGUAGE sql AS $$
SELECT encode(sha256(convert_to(jsonb_build_array(
    (SELECT jsonb_agg(to_jsonb(c) ORDER BY checkpoint_ns,checkpoint_id)
     FROM checkpoints c WHERE thread_id = subject),
    (SELECT jsonb_agg(to_jsonb(b) ORDER BY checkpoint_ns,channel,version)
     FROM checkpoint_blobs b WHERE thread_id = subject),
    (SELECT jsonb_agg(to_jsonb(w) ORDER BY checkpoint_ns,checkpoint_id,task_id,idx)
     FROM checkpoint_writes w WHERE thread_id = subject)
)::text,'UTF8')), 'hex')
$$;

CREATE FUNCTION cutover(subject text, expected text, document bytea, observed text, destination text)
RETURNS text LANGUAGE plpgsql AS $$
DECLARE
    pin text := encode(sha256(document),'hex');
    prior migrated%ROWTYPE;
BEGIN
    LOCK TABLE checkpoints, checkpoint_blobs, checkpoint_writes IN SHARE ROW EXCLUSIVE MODE;
    PERFORM 1 FROM access_state a CROSS JOIN fixture_clock f
        WHERE a.owner_name = subject AND a.active AND a.reviewer = 'rg_review'
          AND a.revision = 1 AND a.expected_digest = pin AND f.tick < a.expires
        FOR UPDATE OF a FOR SHARE OF f;
    IF NOT FOUND OR destination IS DISTINCT FROM 'lightweight/1'
       OR expected IS NULL OR observed IS NULL
       OR EXISTS (SELECT FROM job WHERE owner_name = subject AND state = 'cancelled')
       OR expected IS DISTINCT FROM (SELECT max(checkpoint_id) FROM checkpoints WHERE thread_id = subject)
       OR observed IS DISTINCT FROM thread_seal(subject) THEN
        RETURN 'blocked';
    END IF;
    SELECT * INTO prior FROM migrated WHERE owner_name = subject;
    IF FOUND THEN
        IF prior.seal = observed AND prior.pin = pin AND prior.checkpoint = expected THEN
            RETURN 'replay';
        END IF;
        RETURN 'blocked';
    END IF;
    INSERT INTO saved(owner_name,scope,checkpoint,payload)
        VALUES (subject,'handoff','010',document);
    INSERT INTO migrated(owner_name,checkpoint,target_version,seal,revision,pin)
        VALUES (subject,expected,destination,observed,1,pin);
    RETURN 'moved';
END
$$;

CREATE TABLE outcomes (
    owner_name text PRIMARY KEY REFERENCES dispatch,
    dispatch_id text NOT NULL,
    original_fence integer NOT NULL,
    evidence jsonb NOT NULL,
    units integer NOT NULL CHECK (units = 3)
);

CREATE FUNCTION record_read(subject text, actor text, token integer, attempt text)
RETURNS integer LANGUAGE plpgsql AS $$
BEGIN
    PERFORM 1 FROM access_state a JOIN decision d USING (owner_name,reviewer,revision)
        JOIN job j USING (owner_name) JOIN dispatch x USING (owner_name)
        CROSS JOIN fixture_clock f WHERE a.owner_name = subject AND a.active
        AND a.expected_digest = d.digest AND d.verdict = 'approve' AND f.tick < a.expires
        AND j.state = 'running' AND j.worker = actor AND j.fence = token AND f.tick < j.until_tick
        AND x.fence = token AND x.dispatch_id = attempt AND x.used IS NULL AND x.units >= 3
        FOR UPDATE OF a,j,x FOR SHARE OF f;
    IF NOT FOUND OR EXISTS (SELECT FROM outcomes WHERE owner_name = subject) THEN
        RETURN 0;
    END IF;
    INSERT INTO outcomes
        SELECT subject,attempt,token,convert_from(payload,'UTF8')::jsonb #> '{state,evidence}',3
        FROM saved WHERE owner_name = subject;
    RETURN 1;
END
$$;

CREATE FUNCTION recover_read(subject text) RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    tick_now integer;
    token integer;
    outcome outcomes%ROWTYPE;
BEGIN
    SELECT tick INTO STRICT tick_now FROM fixture_clock FOR SHARE;
    SELECT * INTO outcome FROM outcomes WHERE owner_name = subject;
    IF NOT FOUND THEN RETURN 0; END IF;
    token := claim_job(subject,'recovery',tick_now);
    IF token IS NULL THEN RETURN 0; END IF;
    UPDATE dispatch SET fence = token
        WHERE owner_name = subject AND dispatch_id = outcome.dispatch_id
        AND fence = outcome.original_fence AND used IS NULL;
    IF NOT FOUND OR finish(subject,'recovery',token,outcome.dispatch_id,outcome.units) <> 1 THEN
        RAISE EXCEPTION 'Cannot reconcile recovered dispatch';
    END IF;
    RETURN 1;
END
$$;
REVOKE EXECUTE ON FUNCTION thread_seal(text),cutover(text,text,bytea,text,text),
    record_read(text,text,integer,text),recover_read(text) FROM PUBLIC;
