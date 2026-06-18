-- Examples for Ask the Pond.
-- The live Dive avoids runtime embedding() calls; MotherDuck embeddings are persisted ahead of time.

SELECT
  s.label,
  s.entity_class,
  s.semantic_zone,
  s.short_context,
  array_cosine_similarity(q.query_embedding, s.embedding_rich) AS similarity
FROM what_the_duck.v_semantic_search_index AS s,
     what_the_duck.preset_query_embeddings AS q
WHERE s.embedding_rich IS NOT NULL
  AND q.preset_id = 'lakehouse'
ORDER BY similarity DESC
LIMIT 10;

-- Optional plain-text search over release summaries for typed custom text.
SELECT
  version,
  codename,
  common_name,
  feature_summary
FROM what_the_duck.duckdb_releases
WHERE contains(lower(feature_summary), 'encryption')
   OR contains(lower(feature_summary), 'iceberg');
