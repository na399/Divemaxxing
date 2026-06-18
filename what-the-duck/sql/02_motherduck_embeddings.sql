-- Run this in MotherDuck after loading the seed tables.
-- MotherDuck embedding() is a preview AI function. Store results; do not recompute in every dashboard query.

UPDATE what_the_duck.release_embedding_stages
SET embedding = embedding(embedded_text)
WHERE embedding IS NULL;

UPDATE what_the_duck.semantic_entities
SET embedding_rich = embedding(rich_context)
WHERE embedding_rich IS NULL;

CREATE OR REPLACE TABLE what_the_duck.preset_query_embeddings AS
SELECT
  preset_id,
  label,
  query_text,
  display_order,
  embedding(query_text) AS query_embedding,
  current_timestamp AS embedded_at
FROM what_the_duck.semantic_query_presets;

-- Completeness checks.
SELECT 'release_embedding_stages_missing' AS check_name, COUNT(*) AS n_missing
FROM what_the_duck.release_embedding_stages
WHERE embedding IS NULL
UNION ALL
SELECT 'semantic_entities_missing' AS check_name, COUNT(*) AS n_missing
FROM what_the_duck.semantic_entities
WHERE embedding_rich IS NULL
UNION ALL
SELECT 'preset_query_embeddings_missing' AS check_name, COUNT(*) AS n_missing
FROM what_the_duck.preset_query_embeddings
WHERE query_embedding IS NULL;
