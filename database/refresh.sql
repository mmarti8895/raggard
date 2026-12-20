-- The trusted publisher stages the complete revision in the same transaction.
WITH requested (revision) AS (VALUES (%s::bigint))
UPDATE rg.access AS a SET revision = r.revision, epoch = a.epoch + 1
FROM requested AS r
WHERE a.tenant_id = %s AND a.node_id = %s AND a.source_id = %s
  AND a.principal = %s AND a.epoch = %s
  AND r.revision > a.revision AND NOT a.revoked
  AND a.observed_at <= clock_timestamp() AND clock_timestamp() < a.expires_at
  AND EXISTS (
      SELECT FROM rg.evidence AS e
      WHERE e.tenant_id = a.tenant_id AND e.node_id = a.node_id
        AND e.source_id = a.source_id AND e.revision = r.revision
  );
