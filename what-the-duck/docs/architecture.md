# Architecture

```text
DuckDB release calendar + release notes
        ↓
curated release/species/features CSV
        ↓
MotherDuck tables
        ↓
MotherDuck embedding() for semantic vectors
        ↓
local projection script for 2D coordinates
        ↓
MotherDuck views
        ↓
Dive React component via useSQLQuery
```

## Tables

- `what_the_duck.duckdb_releases`
- `what_the_duck.release_feature_tags`
- `what_the_duck.release_embedding_stages`
- `what_the_duck.semantic_entities`
- `what_the_duck.species_map_points`
- `what_the_duck.species_country_summary`

## Views consumed by the Dive

- `what_the_duck.v_release_cards`
- `what_the_duck.v_semantic_map`
- `what_the_duck.v_duckmarks`
- `what_the_duck.v_map_points`
- `what_the_duck.v_search_index`

## Why projection is local

MotherDuck handles vector generation and similarity search. The 2D projection is visualization prep. Running UMAP locally avoids making the Dive do unnecessary frontend math gymnastics, which would be rude to both the browser and the duck.
