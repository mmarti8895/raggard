-- Only the role's current projection participates in scoring or limiting.
BEGIN;
CREATE OR REPLACE FUNCTION rg.rank(
    tenant text, node text, query_vector public.vector, max_hits integer
)
RETURNS TABLE (
    source_id text, revision bigint, locator text, excerpt text,
    content_sha256 text, distance double precision
)
LANGUAGE sql SECURITY INVOKER
SET search_path = pg_catalog
AS $$
    SELECT e.source_id, e.revision, e.locator, e.excerpt,
           encode(sha256(convert_to(e.excerpt, 'UTF8')), 'hex'),
           e.embedding OPERATOR(public.<=>) query_vector AS distance
    FROM rg.evidence e
    WHERE e.tenant_id = tenant AND e.node_id = node
      AND public.vector_dims(query_vector) = 256 AND public.vector_norm(query_vector) > 0
    ORDER BY distance, e.source_id, e.locator
    LIMIT CASE WHEN max_hits BETWEEN 1 AND 64 THEN max_hits ELSE 0 END
$$;
REVOKE ALL ON FUNCTION rg.rank(text, text, public.vector, integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION rg.rank(text, text, public.vector, integer) TO rg_reader;
COMMIT;
