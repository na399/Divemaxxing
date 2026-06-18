-- Replace ${DATA_DIR} with an absolute or relative path to data/seed.
-- scripts/build_seed_database.py does this replacement for local DuckDB.

DELETE FROM what_the_duck.duckdb_releases;
INSERT INTO what_the_duck.duckdb_releases
SELECT
  version,
  CAST(release_date AS DATE),
  CAST(is_patch AS BOOLEAN),
  CAST(is_lts AS BOOLEAN),
  codename,
  scientific_name,
  common_name,
  taxon_genus,
  taxon_species,
  CAST(is_fictional AS BOOLEAN),
  CAST(is_extinct AS BOOLEAN),
  region_summary,
  feature_summary,
  feature_tags_text,
  release_url,
  taxonomy_match_status,
  NULLIF(CAST(gbif_taxon_key AS VARCHAR), '')::BIGINT
FROM read_csv_auto('${DATA_DIR}/duckdb_releases.csv', header = true, ignore_errors = true);

DELETE FROM what_the_duck.species_conservation_status;
INSERT INTO what_the_duck.species_conservation_status
SELECT
  scientific_name,
  status_code,
  status_label,
  status_authority,
  source_url,
  source_citation,
  CAST(accessed_on AS DATE)
FROM read_csv_auto('${DATA_DIR}/species_conservation_status.csv', header = true);

DELETE FROM what_the_duck.species_fun_facts;
INSERT INTO what_the_duck.species_fun_facts
SELECT
  scientific_name,
  fact_text,
  source_label,
  source_url
FROM read_csv_auto('${DATA_DIR}/species_fun_facts.csv', header = true);

DELETE FROM what_the_duck.release_feature_tags;
INSERT INTO what_the_duck.release_feature_tags
SELECT version, tag, tag_weight::INTEGER, evidence_text
FROM read_csv_auto('${DATA_DIR}/release_feature_tags.csv', header = true);

DELETE FROM what_the_duck.release_embedding_stages;
INSERT INTO what_the_duck.release_embedding_stages (
  version, codename, stage_order, stage_name, stage_label, embedded_text, x_umap, y_umap
)
SELECT
  version,
  codename,
  stage_order::INTEGER,
  stage_name,
  stage_label,
  embedded_text,
  x_umap::DOUBLE,
  y_umap::DOUBLE
FROM read_csv_auto('${DATA_DIR}/release_embedding_stages.csv', header = true);

DELETE FROM what_the_duck.semantic_entities;
INSERT INTO what_the_duck.semantic_entities (
  entity_id, label, entity_class, semantic_zone, short_context, rich_context,
  source_url, source_label, display_order, display_size, x_umap, y_umap
)
SELECT
  entity_id,
  label,
  entity_class,
  semantic_zone,
  short_context,
  rich_context,
  source_url,
  source_label,
  display_order::INTEGER,
  display_size::DOUBLE,
  x_umap::DOUBLE,
  y_umap::DOUBLE
FROM read_csv_auto('${DATA_DIR}/semantic_entities.csv', header = true);

DELETE FROM what_the_duck.semantic_query_presets;
INSERT INTO what_the_duck.semantic_query_presets
SELECT
  preset_id,
  label,
  query_text,
  display_order::INTEGER
FROM read_csv_auto('${DATA_DIR}/semantic_query_presets.csv', header = true);

DELETE FROM what_the_duck.species_map_points;
INSERT INTO what_the_duck.species_map_points
SELECT
  version,
  codename,
  scientific_name,
  common_name,
  country_name,
  lat::DOUBLE,
  lon::DOUBLE,
  n_records::BIGINT,
  point_type,
  label
FROM read_csv_auto('${DATA_DIR}/species_map_points_sample.csv', header = true);

DELETE FROM what_the_duck.species_country_summary;
INSERT INTO what_the_duck.species_country_summary
SELECT
  version,
  codename,
  scientific_name,
  common_name,
  country_code,
  country_name,
  occurrence_count::BIGINT,
  NULLIF(CAST(first_year AS VARCHAR), '')::INTEGER,
  NULLIF(CAST(latest_year AS VARCHAR), '')::INTEGER,
  NULLIF(CAST(centroid_lon AS VARCHAR), '')::DOUBLE,
  NULLIF(CAST(centroid_lat AS VARCHAR), '')::DOUBLE,
  summary_note
FROM read_csv_auto('${DATA_DIR}/species_country_summary_sample.csv', header = true, ignore_errors = true);
