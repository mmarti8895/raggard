-- Deny before cleanup. The updated epoch fences any in-flight publisher.
UPDATE rg.access SET revoked = true, epoch = epoch + 1
WHERE tenant_id = %s AND node_id = %s AND source_id = %s
  AND principal = %s AND epoch = %s AND NOT revoked;
