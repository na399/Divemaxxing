# DuckWorth Acceptance Checklist

Current accepted live Dive: **v69**, `51ab3fec-8cfd-43b1-8ff3-0b6612305ee6`.

Primary evidence:

- `uv run --no-project --with-requirements requirements.txt python scripts/validate_synthetic_data.py`
- `uv run --no-project --with-requirements requirements.txt --with pytest python -m pytest tests -q`
- `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode motherduck --create-dive`
- `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode existing --create-dive`
- `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --smoke-only`
- MotherDuck smoke output reports `projection: method=umap, metric=l2_normalized_umap_cosine`.
- MotherDuck MCP confirms dense real embeddings: sampled product vectors have 512 dimensions and 0 exact zero entries.
- MotherDuck MCP preview shows v69 using the required share-backed resource; fresh share verification confirms dense embedding/projection tables are present.

## Data

- [x] `synthetic_products.csv` exists.
- [x] `synthetic_sales_line_items.csv` exists.
- [x] `search_examples.csv` exists.
- [x] No hunting or weapon-adjacent products appear in the synthetic catalog.
- [x] Product families are interpretable.
- [x] Sales data has multiple months, regions, and channels.

## MotherDuck SQL

- [x] `products` table created.
- [x] `sales_line_items` table created.
- [x] `product_embeddings` table created.
- [x] `preset_query_embeddings` table created.
- [x] `monthly_product_sales` table created.
- [x] `product_semantic_projection` table created.
- [x] `embedding_health` view shows zero null embeddings.
- [x] SQL macros compile.
- [x] `product_semantic_projection` uses `projection_method = 'umap'` and `projection_metric = 'l2_normalized_umap_cosine'`.

## Smoke query

Run:

```sql
SELECT *
FROM "duckworth"."main".semantic_shelf_kpis(
  'baby_bath',
  'cute duck gifts for baby bath time',
  0.75,
  DATE '2025-01-01',
  DATE '2026-05-01',
  'all',
  'all'
);
```

Expected:

- selected products > 0,
- revenue > 0,
- margin > 0,
- average similarity > 0.

Current default evidence:

- selected products: `18`,
- revenue: `$107.4K`,
- average likeness: `0.770`.

Preset edge-case evidence:

- `Peking` at the `0.65` default minimum likeness includes `18` products with real dense embeddings, avoiding a blank first impression for narrower searches.

## Dive UX

- [x] Default query loads.
- [x] Preset chips work.
- [x] Dice button selects a random preset search.
- [x] Public text box is read-only and explains that internal MotherDuck deployments can enable live text search with `embedding()`.
- [x] Shelf-width slider changes KPI values.
- [x] Semantic Lake renders.
- [x] Sales trend renders.
- [x] Category mix renders.
- [x] Product shelf table renders.
- [x] Product shelf renders as labeled card-style rows on mobile.
- [x] Top takeaway names the lead product family and uses business-facing fit language before the technical notes.
- [x] Technical notes explain embeddings with the shopping recommendation-system analogy before naming `embedding()` and `array_cosine_similarity()`.
- [x] Product row click updates the table selection, Semantic Lake inline note, and selected-product Sales trend overlay.
- [x] Semantic Lake has 105 clickable points while exposing only 3 default keyboard buttons for the labeled top matches.
- [x] Semantic Lake uses a styled hover/focus/selection tooltip and no dashed ripple rings.
- [x] Semantic Lake uses dashed/dotted status cues in addition to color for edge and nearby points.
- [x] Sales Trend includes dollar y-axis labels and a peak-month callout.
- [x] Merchandising call renders after trend/mix and before technical notes.
- [x] The app still makes sense in under one minute.

## Brand

- [x] Uses name **DuckWorth**.
- [x] Uses hero question: **Which products match this search, and what are they worth?**
- [x] Feels fun but useful.
- [x] Does not over-quack. Analytics has suffered enough.
