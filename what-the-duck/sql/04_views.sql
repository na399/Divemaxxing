CREATE OR REPLACE VIEW what_the_duck.v_release_cards AS
SELECT
  r.version,
  r.release_date,
  r.is_patch,
  r.is_lts,
  r.codename,
  r.scientific_name,
  r.common_name,
  r.is_fictional,
  r.is_extinct,
  r.region_summary,
  r.feature_summary,
  r.feature_tags_text,
  r.release_url,
  r.taxonomy_match_status,
  r.gbif_taxon_key,
  cs.status_code AS conservation_status_code,
  cs.status_label AS conservation_status_label,
  cs.status_authority AS conservation_status_authority,
  cs.source_url AS conservation_source_url,
  cs.source_citation AS conservation_source_citation,
  cs.accessed_on AS conservation_accessed_on,
  ff.fact_text AS fun_fact_text,
  ff.source_label AS fun_fact_source_label,
  ff.source_url AS fun_fact_source_url,
  COALESCE(string_agg(t.tag, ', ' ORDER BY t.tag), '') AS primary_feature_tags
FROM what_the_duck.duckdb_releases r
LEFT JOIN what_the_duck.release_feature_tags t
  ON r.version = t.version
LEFT JOIN what_the_duck.species_conservation_status cs
  ON r.scientific_name = cs.scientific_name
LEFT JOIN what_the_duck.species_fun_facts ff
  ON r.scientific_name = ff.scientific_name
GROUP BY ALL;

CREATE OR REPLACE VIEW what_the_duck.v_semantic_map AS
SELECT
  'stage:' || version || ':' || stage_name AS entity_id,
  codename || ' · ' || stage_label AS label,
  'release_stage' AS entity_class,
  stage_label AS semantic_zone,
  embedded_text AS short_context,
  embedded_text AS rich_context,
  'DuckDB release stage' AS source_label,
  x_umap,
  y_umap,
  CASE WHEN stage_name = 'feature_context' THEN 11 ELSE 8 END AS display_size,
  version,
  codename,
  stage_order,
  stage_name
FROM what_the_duck.release_embedding_stages
UNION ALL
SELECT
  entity_id,
  label,
  entity_class,
  semantic_zone,
  short_context,
  rich_context,
  source_label,
  x_umap,
  y_umap,
  display_size,
  NULL AS version,
  NULL AS codename,
  NULL AS stage_order,
  NULL AS stage_name
FROM what_the_duck.semantic_entities;

CREATE OR REPLACE VIEW what_the_duck.v_duckmarks AS
SELECT *
FROM what_the_duck.semantic_entities
WHERE entity_class IN ('duckdb_ecosystem', 'easter_egg', 'culinary_decoy', 'software_decoy', 'format_adjacent')
ORDER BY display_order;

CREATE OR REPLACE VIEW what_the_duck.v_map_points AS
SELECT
  p.version,
  p.codename,
  p.scientific_name,
  p.common_name,
  p.country_name,
  p.lat,
  p.lon,
  p.n_records,
  p.point_type,
  p.label,
  r.taxonomy_match_status,
  r.is_fictional,
  r.is_extinct,
  r.region_summary
FROM what_the_duck.species_map_points p
JOIN what_the_duck.duckdb_releases r
  ON p.version = r.version;

CREATE OR REPLACE VIEW what_the_duck.v_search_index AS
SELECT
  entity_id,
  label,
  entity_class,
  semantic_zone,
  short_context,
  rich_context,
  source_label,
  embedding_rich
FROM what_the_duck.semantic_entities
UNION ALL
SELECT
  'release:' || version AS entity_id,
  version || ' ' || codename AS label,
  'release' AS entity_class,
  'Release Aviary' AS semantic_zone,
  feature_summary AS short_context,
  version || ' ' || codename || ': ' || feature_summary || ' ' || region_summary AS rich_context,
  'DuckDB release summary' AS source_label,
  NULL::FLOAT[512] AS embedding_rich
FROM what_the_duck.duckdb_releases;

CREATE OR REPLACE VIEW what_the_duck.v_semantic_search_index AS
SELECT
  entity_id,
  label,
  entity_class,
  semantic_zone,
  short_context,
  rich_context,
  source_label,
  NULL::VARCHAR AS version,
  NULL::VARCHAR AS codename,
  NULL::VARCHAR AS stage_name,
  embedding_rich
FROM what_the_duck.semantic_entities
WHERE embedding_rich IS NOT NULL
UNION ALL
SELECT
  'stage:' || version || ':' || stage_name AS entity_id,
  codename || ' · ' || stage_label AS label,
  'release_stage' AS entity_class,
  stage_label AS semantic_zone,
  embedded_text AS short_context,
  embedded_text AS rich_context,
  'DuckDB release stage' AS source_label,
  version,
  codename,
  stage_name,
  embedding AS embedding_rich
FROM what_the_duck.release_embedding_stages
WHERE embedding IS NOT NULL;

CREATE OR REPLACE VIEW what_the_duck.embedding_health AS
SELECT
  'release_embedding_stages' AS table_name,
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE embedding IS NULL) AS null_embeddings
FROM what_the_duck.release_embedding_stages
UNION ALL
SELECT
  'semantic_entities' AS table_name,
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE embedding_rich IS NULL) AS null_embeddings
FROM what_the_duck.semantic_entities
UNION ALL
SELECT
  'preset_query_embeddings' AS table_name,
  COUNT(*) AS rows_total,
  COUNT(*) FILTER (WHERE query_embedding IS NULL) AS null_embeddings
FROM what_the_duck.preset_query_embeddings;
