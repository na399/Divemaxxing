# Duckmaxxing 🦆

A MotherDuck Dive project that visualizes DuckDB release codenames as a semantic migration story.

**Tagline:** Tracing how wild ducks turn into digital ducks semantically.

**Thesis:** DuckDB release codenames start as birds, migrate through Latin taxonomy and geography, then land in database infrastructure. MotherDuck lets us explore that journey with persisted `embedding()` vectors, local UMAP coordinates, geospatial context, and an interactive Dive.

No ducks were harmed. Some vectors migrated.

## What is included

- `dives/what-the-duck/what-the-duck.tsx` — production Dive React component using `useSQLQuery` from `@motherduck/react-sql-query`.
- `.dive-preview/` — local Vite preview scaffold with a mock `useSQLQuery` implementation.
- `data/seed/` — complete seed data for all DuckDB codenamed releases, semantic landmarks, preview map points, and feature tags.
- `sql/` — schema, seed loading, MotherDuck embedding generation, spatial processing, and view definitions.
- `scripts/` — loaders, GBIF request helper, projection helper, seed validation, and Dive deployment.

## Quick local preview

```bash
cd .dive-preview
pnpm install
pnpm dev
```

Open <http://localhost:5173>.

The preview uses static seed data and a mock SQL hook. It does **not** require a MotherDuck token. Tiny mercy, enjoy it while it lasts.

## Validate seed data

```bash
uv run --no-project --with-requirements requirements.txt python scripts/validate_seed.py
```

## Build a local DuckDB database

```bash
uv run --no-project --with-requirements requirements.txt python scripts/build_seed_database.py --database what_the_duck.duckdb
```

## Load into MotherDuck

```bash
export MOTHERDUCK_TOKEN="..."
uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck_db --embedding-mode motherduck
```

`--embedding-mode motherduck` calls MotherDuck `embedding()` once to populate stored `FLOAT[512]` vectors for release stages, semantic entities, and preset queries. The loader then runs local Python UMAP over those generated vectors and persists the refreshed 2D coordinates back to MotherDuck.
If your shell exports `motherduck_token` instead, the loader and deployer will use that too.

Run a read-only smoke check after loading:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck_db --smoke-only
```

## Deploy the Dive

```bash
export MOTHERDUCK_TOKEN="..."
uv run --no-project --with-requirements requirements.txt python scripts/deploy_dive.py --database what_the_duck_db
```

If `dives/what-the-duck/dive_metadata.json` contains an `id`, the script updates the Dive. Otherwise it creates a new one and writes the returned ID back to metadata.

## Production geo workflow

The seed map points are representative preview data, not authoritative occurrence records. For accurate maps:

1. Resolve species names with GBIF.
2. Request GBIF occurrence downloads in `SIMPLE_PARQUET`.
3. Download Parquet data.
4. Run `sql/03_spatial_geo.sql` with Natural Earth country polygons.
5. Replace preview `species_map_points` and `species_country_summary` with real GBIF-derived rollups.

See `docs/data_sources.md` for source strategy and caveats.

## Divemaxxing submission

- Most Creative packet: [`docs/most_creative_submission.md`](docs/most_creative_submission.md)
- Copy-ready gallery sheet: [`docs/gallery_submission_final.md`](docs/gallery_submission_final.md)
- Live Dive: <https://app.motherduck.com/dives/823db4d1-48f2-4144-8008-37fdff4e7d8b>
- Current verified live version: `23`
- Latest creative exhibit: **Wildest Migration Postcards**, computed from the five-stage UMAP route distance for each release.
- Submission proof command: `make verify-submission` writes Markdown, JSON, and rendered-preview screenshot evidence into `../temp/duckmaxxing-submission/`.

## Project structure

```text
what-the-duck/
├─ data/seed/                 # curated CSV seed data
├─ dives/what-the-duck/        # production Dive component
├─ sql/                        # MotherDuck/DuckDB setup SQL
├─ scripts/                    # ETL, GBIF, deploy, projection helpers
├─ .dive-preview/              # local Vite preview with mock SQL hook
└─ docs/                       # architecture and data-source notes
```

## Important caveats

- GBIF points are occurrence records, not full ecological ranges.
- 2D embedding maps are local UMAP projections of persisted MotherDuck `embedding()` vectors, not sacred geometry handed down by the Duck Oracle.
- The production UI is story-first: a large semantic migration map, selected-release inspector, compact physical map, timeline, and SQL notes. The older search/bookmark/easter-egg panels are intentionally not part of the public-facing Dive.
- Dives and MotherDuck AI functions are public-preview surfaces and may change.
- Keep the embedded text under MotherDuck's `embedding()` input limit.
- Do not use private or sensitive data here. Release notes and bird taxonomy are safe; hospital data is not, despite what chaos may suggest.
