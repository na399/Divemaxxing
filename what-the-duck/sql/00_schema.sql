CREATE SCHEMA IF NOT EXISTS what_the_duck;

CREATE TABLE IF NOT EXISTS what_the_duck.duckdb_releases (
  version TEXT PRIMARY KEY,
  release_date DATE,
  is_patch BOOLEAN,
  is_lts BOOLEAN,
  codename TEXT,
  scientific_name TEXT,
  common_name TEXT,
  taxon_genus TEXT,
  taxon_species TEXT,
  is_fictional BOOLEAN,
  is_extinct BOOLEAN,
  region_summary TEXT,
  feature_summary TEXT,
  feature_tags_text TEXT,
  release_url TEXT,
  taxonomy_match_status TEXT,
  gbif_taxon_key BIGINT
);

CREATE TABLE IF NOT EXISTS what_the_duck.species_conservation_status (
  scientific_name TEXT PRIMARY KEY,
  status_code TEXT,
  status_label TEXT,
  status_authority TEXT,
  source_url TEXT,
  source_citation TEXT,
  accessed_on DATE
);

CREATE TABLE IF NOT EXISTS what_the_duck.species_fun_facts (
  scientific_name TEXT PRIMARY KEY,
  fact_text TEXT,
  source_label TEXT,
  source_url TEXT
);

CREATE TABLE IF NOT EXISTS what_the_duck.release_feature_tags (
  version TEXT,
  tag TEXT,
  tag_weight INTEGER,
  evidence_text TEXT
);

CREATE TABLE IF NOT EXISTS what_the_duck.release_embedding_stages (
  version TEXT,
  codename TEXT,
  stage_order INTEGER,
  stage_name TEXT,
  stage_label TEXT,
  embedded_text TEXT,
  embedding FLOAT[512],
  x_umap DOUBLE,
  y_umap DOUBLE,
  PRIMARY KEY (version, stage_name)
);

CREATE TABLE IF NOT EXISTS what_the_duck.semantic_entities (
  entity_id TEXT PRIMARY KEY,
  label TEXT,
  entity_class TEXT,
  semantic_zone TEXT,
  short_context TEXT,
  rich_context TEXT,
  source_url TEXT,
  source_label TEXT,
  display_order INTEGER,
  display_size DOUBLE,
  embedding_rich FLOAT[512],
  x_umap DOUBLE,
  y_umap DOUBLE
);

CREATE TABLE IF NOT EXISTS what_the_duck.semantic_query_presets (
  preset_id TEXT PRIMARY KEY,
  label TEXT,
  query_text TEXT,
  display_order INTEGER
);

CREATE TABLE IF NOT EXISTS what_the_duck.preset_query_embeddings (
  preset_id TEXT PRIMARY KEY,
  label TEXT,
  query_text TEXT,
  display_order INTEGER,
  query_embedding FLOAT[512],
  embedded_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS what_the_duck.semantic_projection_metadata (
  projection_method TEXT,
  projection_metric TEXT,
  projection_n_neighbors INTEGER,
  projection_min_dist DOUBLE,
  projection_spread DOUBLE,
  projected_rows INTEGER,
  projected_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS what_the_duck.species_map_points (
  version TEXT,
  codename TEXT,
  scientific_name TEXT,
  common_name TEXT,
  country_name TEXT,
  lat DOUBLE,
  lon DOUBLE,
  n_records BIGINT,
  point_type TEXT,
  label TEXT
);

CREATE TABLE IF NOT EXISTS what_the_duck.basemap_geojson (
  name TEXT PRIMARY KEY,
  source TEXT,
  geojson TEXT,
  loaded_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS what_the_duck.photo_thumbs (
  scientific_name TEXT,
  data_url TEXT,
  creator TEXT,
  license TEXT,
  source_url TEXT,
  loaded_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS what_the_duck.species_country_summary (
  version TEXT,
  codename TEXT,
  scientific_name TEXT,
  common_name TEXT,
  country_code TEXT,
  country_name TEXT,
  occurrence_count BIGINT,
  first_year INTEGER,
  latest_year INTEGER,
  centroid_lon DOUBLE,
  centroid_lat DOUBLE,
  summary_note TEXT
);

-- Optional production table populated from GBIF occurrence downloads.
CREATE TABLE IF NOT EXISTS what_the_duck.gbif_occurrences (
  gbif_id TEXT,
  scientific_name TEXT,
  taxon_key BIGINT,
  event_date DATE,
  year INTEGER,
  basis_of_record TEXT,
  country_code TEXT,
  decimal_latitude DOUBLE,
  decimal_longitude DOUBLE,
  coordinate_uncertainty_meters DOUBLE,
  has_geospatial_issues BOOLEAN
);
