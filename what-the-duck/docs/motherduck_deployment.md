# MotherDuck deployment notes

## 1. Load data

```bash
export MOTHERDUCK_TOKEN="..."
uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck_db --embedding-mode motherduck
```

The scripts also accept `motherduck_token`, which is useful for local shells that keep the token under that name.

`motherduck` is the expected contest deployment path for this project: it computes vectors with MotherDuck `embedding()`, stores them in MotherDuck, runs Python UMAP locally over those stored vectors, then persists the refreshed coordinates. The live Dive does not call `embedding()` at render time.

Run a read-only smoke check after any load:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck_db --smoke-only
```

## 2. Optional: produce real geo tables

1. Download Natural Earth country polygons.
2. Request GBIF occurrence downloads with `scripts/fetch_gbif.py`.
3. Replace placeholders in `sql/03_spatial_geo.sql`:
   - `${NATURAL_EARTH_ADMIN0_GEOJSON}`
   - `${GBIF_PARQUET_GLOB}`
4. Run it in MotherDuck/DuckDB.

## 3. Project embeddings

Export embedding arrays and run:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/project_embeddings.py --out data/processed/projected_coordinates.csv
```

Then load `x_umap` and `y_umap` back into `release_embedding_stages` and `semantic_entities`.

The loader now runs this step automatically after MotherDuck embeddings are generated. The standalone projection script remains useful when experimenting with exported vectors.

## 4. Deploy Dive

```bash
uv run --no-project --with-requirements requirements.txt python scripts/deploy_dive.py --database what_the_duck_db
```

The Dive source imports:

```tsx
import { useSQLQuery } from "@motherduck/react-sql-query";
```

That is the production Dive runtime import. The local preview aliases this package to `.dive-preview/src/md-sdk.tsx`.
