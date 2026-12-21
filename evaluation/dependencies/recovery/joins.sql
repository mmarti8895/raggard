-- Disposable controller extension for two required read branches per saved root.
-- Source RLS needs the migration marker even when the target becomes unreadable.
REVOKE SELECT ON migrated FROM rg_alpha, rg_bravo;
GRANT SELECT (owner_name) ON migrated TO rg_alpha, rg_bravo;

CREATE VIEW current_owner WITH (security_barrier = true) AS
SELECT m.owner_name
FROM migrated m JOIN access_state a USING (owner_name, revision) CROSS JOIN fixture_clock f
WHERE m.owner_name = current_user AND a.active AND a.expected_digest = m.pin
  AND a.reviewer = 'rg_review' AND f.tick < a.expires;
GRANT SELECT ON current_owner TO rg_alpha, rg_bravo;

CREATE POLICY current_grant ON access_state AS RESTRICTIVE FOR SELECT USING (
    EXISTS (SELECT FROM current_owner c WHERE c.owner_name = access_state.owner_name)
);
ALTER POLICY current_transfer ON saved USING (
    EXISTS (SELECT FROM current_owner c WHERE c.owner_name = saved.owner_name)
);

CREATE TABLE grant_history (
    seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_name text NOT NULL REFERENCES access_state,
    revision integer NOT NULL,
    active boolean NOT NULL,
    digest text NOT NULL,
    reviewer text NOT NULL,
    expires integer NOT NULL
);
CREATE FUNCTION track_grant() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.revision <= OLD.revision THEN
        RAISE EXCEPTION 'Grant revision must advance';
    END IF;
    INSERT INTO grant_history (owner_name, revision, active, digest, reviewer, expires)
        VALUES (NEW.owner_name, NEW.revision, NEW.active, NEW.expected_digest, NEW.reviewer, NEW.expires);
    RETURN NEW;
END
$$;
INSERT INTO grant_history (owner_name, revision, active, digest, reviewer, expires)
    SELECT owner_name, revision, active, expected_digest, reviewer, expires
    FROM access_state ORDER BY owner_name;
CREATE TRIGGER track_grant AFTER UPDATE ON access_state FOR EACH ROW EXECUTE FUNCTION track_grant();

CREATE TABLE read_slot (
    owner_name text REFERENCES job,
    branch text CHECK (branch IN ('left', 'right')),
    revision integer NOT NULL,
    pin text NOT NULL,
    units integer NOT NULL CHECK (units > 0),
    original_fence integer NOT NULL CHECK (original_fence > 0),
    used integer CHECK (used BETWEEN 0 AND units),
    evidence jsonb,
    settled_fence integer CHECK (settled_fence >= original_fence),
    PRIMARY KEY (owner_name, branch),
    FOREIGN KEY (owner_name, revision, pin) REFERENCES migrated (owner_name, revision, pin),
    CHECK ((used IS NULL) = (evidence IS NULL)),
    CHECK (settled_fence IS NULL OR used IS NOT NULL)
);

ALTER TABLE grant_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE read_slot ENABLE ROW LEVEL SECURITY;

CREATE VIEW join_balance WITH (security_invoker = true) AS
WITH totals AS (
    SELECT owner_name,
        coalesce(sum(used) FILTER (WHERE settled_fence IS NOT NULL),0) AS charged,
        coalesce(sum(units) FILTER (WHERE settled_fence IS NULL),0) AS pending
    FROM read_slot GROUP BY owner_name
)
SELECT owner_name, spent + coalesce(charged,0) AS spent,
    reserved + coalesce(pending,0) AS reserved,
    remaining - coalesce(charged,0) - coalesce(pending,0) AS remaining
FROM balances LEFT JOIN totals USING (owner_name);

-- Keep the original one-dispatch functions out of this fixture's accounting path.
CREATE FUNCTION guard_join() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_TABLE_NAME = 'dispatch' THEN
        RAISE EXCEPTION 'Single dispatch disabled';
    END IF;
    IF 2 <> (
        SELECT count(*) FROM read_slot r JOIN access_state a USING (owner_name, revision)
        JOIN saved s USING (owner_name) JOIN decision d USING (owner_name, revision, reviewer)
        CROSS JOIN fixture_clock f
        WHERE r.owner_name = NEW.owner_name AND a.active AND f.tick < a.expires
          AND r.pin = NEW.digest AND r.pin = a.expected_digest AND r.pin = s.digest
          AND r.pin = d.digest AND d.verdict = 'approve'
          AND r.evidence = (convert_from(s.payload,'UTF8')::jsonb #> '{state,evidence}')
          AND r.settled_fence <= NEW.fence
    ) THEN
        RAISE EXCEPTION 'Incomplete or unauthorized join';
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER require_join BEFORE INSERT ON publication FOR EACH ROW EXECUTE FUNCTION guard_join();
CREATE TRIGGER prevent_mixing BEFORE INSERT ON dispatch FOR EACH ROW EXECUTE FUNCTION guard_join();

CREATE FUNCTION apply_read(subject text, actor text, token integer, digest_pin text,
                         slot text, operation text, amount integer)
RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    now_tick integer;
    source jsonb;
    rev integer;
BEGIN
    LOCK TABLE checkpoints, checkpoint_blobs, checkpoint_writes IN SHARE MODE;
    SELECT tick INTO STRICT now_tick FROM fixture_clock FOR SHARE;
    SELECT a.revision, convert_from(s.payload,'UTF8')::jsonb #> '{state,evidence}' INTO rev, source
        FROM access_state a JOIN decision d USING (owner_name, reviewer, revision)
        JOIN migrated m USING (owner_name, revision) JOIN saved s USING (owner_name)
        WHERE a.owner_name = subject AND a.active AND a.expected_digest = digest_pin
          AND d.digest = digest_pin AND d.verdict = 'approve' AND now_tick < a.expires
          AND s.digest = digest_pin AND m.pin = digest_pin AND m.seal = thread_seal(subject)
        FOR UPDATE OF a;
    IF NOT FOUND THEN RETURN 0; END IF;
    PERFORM 1 FROM job WHERE owner_name = subject AND state = 'running'
        AND worker = actor AND fence = token AND now_tick < until_tick FOR UPDATE;
    IF NOT FOUND THEN RETURN 0; END IF;

    IF operation = 'reserve' THEN
        INSERT INTO read_slot (owner_name, branch, revision, pin, units, original_fence)
            SELECT subject, slot, rev, digest_pin, amount, token FROM join_balance
            WHERE owner_name = subject AND amount BETWEEN 1 AND remaining AND slot IN ('left','right')
            ON CONFLICT DO NOTHING;
    ELSIF operation = 'record' THEN
        UPDATE read_slot SET used = amount, evidence = source
            WHERE owner_name = subject AND revision = rev AND pin = digest_pin AND branch = slot
              AND used IS NULL AND original_fence = token AND amount BETWEEN 0 AND units;
    ELSIF operation = 'settle' AND amount IS NULL THEN
        UPDATE read_slot SET settled_fence = token
            WHERE owner_name = subject AND revision = rev AND pin = digest_pin AND branch = slot
              AND settled_fence IS NULL AND evidence = source AND original_fence <= token;
        IF NOT FOUND THEN RETURN 0; END IF;
        IF (SELECT count(settled_fence) FROM read_slot
            WHERE owner_name = subject AND revision = rev AND pin = digest_pin) = 2 THEN
            IF publish_job(subject,actor,token,now_tick) <> 1 THEN
                RAISE EXCEPTION 'Publication failed';
            END IF;
            INSERT INTO journal VALUES (subject,'publication',now_tick);
        END IF;
        RETURN 1;
    ELSE
        RETURN 0;
    END IF;
    RETURN CASE WHEN FOUND THEN 1 ELSE 0 END;
END
$$;
REVOKE EXECUTE ON FUNCTION track_grant(), guard_join(), apply_read(text,text,integer,text,text,text,integer)
    FROM PUBLIC;
