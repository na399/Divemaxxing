-- DuckWorth embeddings
-- Requires MotherDuck because embedding() is a MotherDuck AI SQL function.
-- Uses the default text-embedding-3-small model, returning FLOAT[512].

CREATE OR REPLACE TABLE product_embeddings AS
SELECT
  product_id,
  search_text,
  embedding(search_text) AS product_embedding,
  current_timestamp AS embedded_at
FROM products
WHERE is_active = true;

CREATE OR REPLACE TABLE preset_query_embeddings AS
SELECT
  preset_id,
  label,
  query_text,
  default_threshold,
  embedding(query_text) AS query_embedding,
  current_timestamp AS embedded_at
FROM search_examples;

CREATE OR REPLACE VIEW embedding_health AS
SELECT
  'product_embeddings' AS table_name,
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE product_embedding IS NULL) AS null_embeddings
FROM product_embeddings
UNION ALL
SELECT
  'preset_query_embeddings' AS table_name,
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE query_embedding IS NULL) AS null_embeddings
FROM preset_query_embeddings;

-- Re-run this if usage limits return NULL embeddings:
-- UPDATE product_embeddings
-- SET product_embedding = embedding(search_text), embedded_at = current_timestamp
-- WHERE product_embedding IS NULL AND search_text IS NOT NULL;
