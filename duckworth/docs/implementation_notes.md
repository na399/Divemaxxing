# DuckWorth Implementation Notes

## Core idea

DuckWorth is intentionally not a model-training demo. It is a semantic-search analytics demo:

```text
product catalog text
  -> MotherDuck embedding()
  -> cosine similarity against a search
  -> L2-normalized Semantic Lake UMAP projection
  -> D3-assisted lake rendering
  -> threshold selection
  -> sales rollup
  -> interactive Dive
```

## Why no hunting exclusion model?

The synthetic catalog excludes hunting and weapon-adjacent products up front. That keeps the app focused on semantic search and sales analytics instead of building a second negative classifier.

## Main SQL flow

1. Load `products` and `sales_line_items`.
2. Create `product_embeddings` using `embedding(search_text)`.
3. Create `preset_query_embeddings` for the chip searches.
4. Create `monthly_product_sales` for fast rollups.
5. Create `product_semantic_projection` from L2-normalized stored product vectors using local Python UMAP, then persist those coordinates back to MotherDuck.
6. Create table macros used by the Dive.

## Dives queries

The Dive calls these macros:

- `semantic_product_search(...)`
- `semantic_shelf_kpis(...)`
- `semantic_shelf_trend(...)`
- `semantic_family_mix(...)`

## Runtime embedding behavior

Preset chips use stored query embeddings through `preset_query_embeddings`.

The public Dive uses preset searches backed by stored query embeddings. The text field is read-only in public gallery mode because shared Dives cannot reliably call account-specific live `embedding()` for arbitrary visitor text. The user-facing explanation should frame this like a shopping-site recommendation system: find the products the shopper likely meant, even without exact product words or spelling. In an internal MotherDuck deployment, custom text searches can use `embedding(custom_text)` in the same flow.

## Semantic projection

Semantic Lake L2-normalizes each stored `product_embeddings` vector, runs UMAP with cosine distance over those unit vectors, and writes the two-dimensional result to `product_semantic_projection`.

This keeps the Dive runtime simple: MotherDuck SQL scores semantic fit with raw `array_cosine_similarity()` in the original embedding space, while Semantic Lake reads a persisted UMAP projection table instead of recomputing embeddings or layout in React. D3 is used only for SVG scales, circle radii, and deterministic label collision. The 2D map is for visual orientation; product ranking and KPIs do not use screen-space distance.

## Custom database name

The project defaults to a MotherDuck database named `duckworth`. The Dive and macros use fully qualified names such as:

```sql
"duckworth"."main".semantic_product_search(...)
```

If you rename the database, update:

- the fully qualified query strings and `REQUIRED_DATABASES` declaration in `dive/DuckWorthDive.jsx`,
- the fully qualified references in `sql/04_create_macros.sql`.

## Fast path for judging

Use the default database name. Run:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/generate_duckworth_data.py
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode existing --create-dive
```

Then demo with preset chips and the dice randomizer. Internal deployments can turn the public read-only text display back into live custom search.
