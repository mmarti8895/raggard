-- One synthetic root, one pending review and at most one new dispatch per export.
CREATE ROLE rg_review LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

CREATE TABLE fixture_clock (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    tick integer NOT NULL
);
INSERT INTO fixture_clock (tick) VALUES (1);

CREATE TABLE review_receipt (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_name text UNIQUE REFERENCES decision NOT NULL,
    reviewer text NOT NULL,
    request_id text NOT NULL,
    request_hash bytea NOT NULL
);
CREATE TABLE journal (
    owner_name text REFERENCES decision,
    event text CHECK (event IN ('decision','publication')),
    tick integer NOT NULL,
    PRIMARY KEY (owner_name, event)
);

CREATE FUNCTION review(subject text, request_id text, pin text, rev integer, choice text)
RETURNS bigint LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, public, pg_temp AS $$
DECLARE
    actor text := session_user;
    now_tick integer;
    intent bytea;
    prior review_receipt%ROWTYPE;
    receipt_id bigint;
BEGIN
    SELECT tick INTO STRICT now_tick FROM fixture_clock FOR SHARE;
    IF request_id IS NULL OR request_id = '' OR choice IS NULL OR choice NOT IN ('approve','deny') THEN
        RETURN NULL;
    END IF;
    -- Lock before reading the receipt so an overlapping retry sees the committed winner.
    PERFORM 1 FROM access_state WHERE owner_name = subject AND active AND reviewer = actor
        AND expected_digest = pin AND revision = rev AND now_tick < expires FOR UPDATE;
    IF NOT FOUND THEN RETURN NULL; END IF;
    intent := sha256(convert_to(jsonb_build_array(subject,actor,pin,rev,choice)::text,'UTF8'));
    SELECT * INTO prior FROM review_receipt WHERE owner_name = subject;
    IF FOUND THEN
        IF prior.reviewer = actor AND prior.request_id = review.request_id AND prior.request_hash = intent THEN
            RETURN prior.id;
        END IF;
        RETURN NULL;
    END IF;
    IF decide(subject,actor,pin,rev,choice,now_tick) <> 1 THEN RETURN NULL; END IF;
    INSERT INTO review_receipt (owner_name,reviewer,request_id,request_hash)
        VALUES (subject,actor,review.request_id,intent) RETURNING id INTO receipt_id;
    INSERT INTO journal VALUES (subject,'decision',now_tick);
    RETURN receipt_id;
END
$$;
REVOKE ALL ON FUNCTION review(text,text,text,integer,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION review(text,text,text,integer,text) TO rg_review;

CREATE TABLE dispatch (
    owner_name text PRIMARY KEY REFERENCES job,
    dispatch_id text NOT NULL,
    fence integer NOT NULL,
    units integer NOT NULL CHECK (units > 0),
    used integer CHECK (used >= 0 AND used <= units)
);

-- The exported reservation has no dispatch ID. Never release it when settling new work.
CREATE VIEW balances AS
WITH inputs AS (
    SELECT owner_name, digest, convert_from(payload,'UTF8')::jsonb #> '{state,budget}' AS budget
    FROM saved
), totals AS (
    SELECT owner_name, digest, (budget->>'limit')::integer AS cap,
        (budget->>'spent')::integer + coalesce(used,0) AS spent,
        (budget->>'reserved')::integer + CASE WHEN used IS NULL THEN coalesce(units,0) ELSE 0 END AS reserved
    FROM inputs LEFT JOIN dispatch USING (owner_name)
)
SELECT owner_name,digest,spent,reserved,cap-spent-reserved AS remaining FROM totals;

CREATE FUNCTION reserve(subject text, worker_id text, token integer, attempt text, amount integer)
RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    now_tick integer;
BEGIN
    SELECT tick INTO STRICT now_tick FROM fixture_clock FOR SHARE;
    PERFORM 1 FROM access_state a JOIN decision d USING (owner_name,reviewer,revision)
        WHERE a.owner_name=subject AND a.active AND a.expected_digest=d.digest
          AND d.verdict='approve' AND now_tick < a.expires FOR UPDATE OF a;
    IF NOT FOUND THEN RETURN 0; END IF;
    PERFORM 1 FROM job WHERE owner_name=subject AND state='running' AND worker=worker_id
        AND fence=token AND now_tick < until_tick FOR UPDATE;
    IF NOT FOUND THEN RETURN 0; END IF;
    INSERT INTO dispatch (owner_name,dispatch_id,fence,units)
        SELECT subject,attempt,token,amount FROM balances
        WHERE owner_name=subject AND amount BETWEEN 1 AND remaining
        ON CONFLICT DO NOTHING;
    RETURN CASE WHEN FOUND THEN 1 ELSE 0 END;
END
$$;

CREATE FUNCTION finish(subject text, worker_id text, token integer, attempt text, actual integer)
RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    now_tick integer;
BEGIN
    SELECT tick INTO STRICT now_tick FROM fixture_clock FOR SHARE;
    IF publish_job(subject,worker_id,token,now_tick) <> 1 THEN RETURN 0; END IF;
    UPDATE dispatch SET used=actual WHERE owner_name=subject AND dispatch_id=attempt
        AND fence=token AND used IS NULL AND actual BETWEEN 0 AND units;
    IF NOT FOUND THEN RAISE EXCEPTION 'Unmatched synthetic usage'; END IF;
    INSERT INTO journal VALUES (subject,'publication',now_tick);
    RETURN 1;
END
$$;

REVOKE EXECUTE ON FUNCTION reserve(text,text,integer,text,integer),
    finish(text,text,integer,text,integer) FROM PUBLIC;
