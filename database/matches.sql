-- Match Nexus vector mode's three-answer limit and minimum cosine similarity.
SELECT source_id, revision, locator, excerpt, content_sha256, distance
FROM rg.rank(%s, %s, %s, 3)
WHERE distance <= 0.5
ORDER BY distance, source_id, locator;
