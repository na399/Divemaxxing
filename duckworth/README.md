# DuckWorth

**A semantic sales lens powered by MotherDuck.**

> **Find products by meaning. Measure what they’re worth.**

DuckWorth is a complete MotherDuck DiveMaxxing project bundle. It demonstrates semantic product search over a synthetic, duck-themed product catalog, then rolls the selected semantic shelf into sales analytics.

## What DuckWorth shows

A user can choose a preset search like:

```text
cute duck gifts for baby bath time
```

DuckWorth then:

1. uses persisted real query/product embeddings for the public Dive,
2. compares it to stored product embeddings with `array_cosine_similarity()`,
3. filters products using a shelf-width slider backed by a minimum-likeness cutoff,
4. rolls the selected products into revenue, margin, units, category mix, and trend analytics,
5. guides judges through search, worth, Semantic Lake, and product shelf inside a MotherDuck Dive.

## Project structure

```text
duckworth/
├── README.md
├── requirements.txt
├── Makefile
├── data/
│   ├── synthetic_products.csv
│   ├── synthetic_sales_line_items.csv
│   ├── search_examples.csv
│   ├── data_dictionary.csv
│   └── generation_summary.csv
├── scripts/
│   ├── generate_duckworth_data.py
│   ├── validate_synthetic_data.py
│   ├── load_to_motherduck.py
│   └── render_create_dive_sql.py
├── sql/
│   ├── 00_create_database.sql
│   ├── 01_load_from_local_csv_template.sql
│   ├── 02_create_embeddings.sql
│   ├── 03_create_marts.sql
│   ├── 04_create_macros.sql
│   ├── 05_create_dive.sql
│   └── 99_drop_duckworth.sql
├── dive/
│   └── DuckWorthDive.jsx
├── docs/
│   ├── acceptance_checklist.md
│   ├── demo_script.md
│   ├── divemaxxing_submission.md
│   ├── implementation_notes.md
│   ├── spec.md
│   └── ui.md
└── tests/
    ├── test_dive_static_contract.py
    ├── test_generated_csvs.py
    └── test_load_to_motherduck.py
```

## Requirements

- Python 3.10+
- A MotherDuck account
- DuckDB Python package with MotherDuck support
- A MotherDuck access token or browser login

Install Python dependencies:

```bash
uv run --no-project --with-requirements requirements.txt python --version
```

MotherDuck authentication options:

```bash
export motherduck_token="<your token>"
# or
export MOTHERDUCK_TOKEN="<your token>"
```

The loader also works with browser-based auth if no token is set, depending on your local DuckDB/MotherDuck setup.

## Quick start

```bash
# 1. Generate deterministic synthetic data
uv run --no-project --with-requirements requirements.txt python scripts/generate_duckworth_data.py

# 2. Validate the data locally
uv run --no-project --with-requirements requirements.txt python scripts/validate_synthetic_data.py

# 3. Load CSVs, reuse persisted real embeddings, create marts/macros, and create a fresh Dive
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode existing --create-dive --force-new-dive
```

The loader creates or reuses the `duckworth` database, loads CSVs, reuses already-persisted real embeddings, creates marts, creates SQL macros, runs smoke checks, and creates a new Dive named **DuckWorth**. Fresh Dive metadata is written to `dive/dive_metadata.json`.

To regenerate product and preset embeddings with MotherDuck AI SQL instead of reusing existing vectors:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode motherduck
```

`toy-local` exists only for offline tests and local experiments. It is blocked from Dive creation unless `--allow-toy-embeddings` is passed explicitly.

Run only the post-deploy smoke checks against an already-loaded database:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --smoke-only
```

## Updating an existing Dive

After editing `dive/DuckWorthDive.jsx`, update the Dive ID stored in `dive/dive_metadata.json`:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --create-dive
```

Or update an explicit existing Dive UUID:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --dive-id "<existing-dive-uuid>"
```

## Manual SQL path

If you prefer copy/paste SQL in MotherDuck:

1. Run `sql/00_create_database.sql`.
2. Edit absolute paths in `sql/01_load_from_local_csv_template.sql`, then run it.
3. Run `sql/02_create_embeddings.sql`.
4. Run `sql/03_create_marts.sql`.
5. Run `sql/04_create_macros.sql`.
6. Run `sql/05_create_dive.sql`.

Regenerate the Dive SQL after changing JSX:

```bash
uv run --no-project --with-requirements requirements.txt python scripts/render_create_dive_sql.py
```

## Core SQL objects

### Tables

- `products`
- `sales_line_items`
- `search_examples`
- `product_embeddings`
- `preset_query_embeddings`
- `monthly_product_sales`
- `product_semantic_projection`
- `product_totals`

### Macros

- `resolved_query_embedding(...)`
- `semantic_product_scores(...)`
- `semantic_product_search(...)`
- `semantic_shelf_kpis(...)`
- `semantic_shelf_trend(...)`
- `semantic_family_mix(...)`
- `semantic_top_products_by_revenue(...)`

Backend-only exploratory macros such as `threshold_sensitivity(...)` and
`keyword_vs_semantic(...)` may exist for smoke checks and analysis, but they are
not shown as top-level panels in the final judged Dive.

Example query:

```sql
SELECT *
FROM "duckworth"."main".semantic_product_search(
  'baby_bath',
  'cute duck gifts for baby bath time',
  0.70,
  DATE '2025-01-01',
  DATE '2026-05-01',
  'all',
  'all'
);
```

## Why synthetic data?

The data is intentionally synthetic so the project can be safe, reproducible, and shaped for a clean visual story. The catalog includes duck-themed products such as bath toys, baby goods, plush toys, kitchen gifts, stationery, decor, party supplies, apparel, and Peking duck cooking products.

It explicitly excludes:

- hunting products,
- duck calls,
- decoys,
- firearms,
- ammunition,
- camo gear,
- blinds,
- waterfowl hunting accessories.

The best filter is not putting the wrong products in the catalog. Revolutionary, apparently.

## Performance notes

DuckWorth keeps the Dive fast by:

- storing product embeddings once,
- storing preset query embeddings once,
- pre-aggregating monthly sales,
- precomputing Semantic Lake UMAP coordinates from L2-normalized stored embeddings,
- using D3 only for SVG scales, radius mapping, and label collision in the lake,
- using table macros to keep queries short,
- limiting displayed product rows.

Complexity:

```text
Semantic search: O(N * D)
Sales rollup over monthly mart: O(P)
```

Where:

- `N` = active products,
- `D` = embedding dimension,
- `P` = monthly product-sales rows after pre-aggregation.

For the bundled data this is intentionally tiny and snappy.

## MotherDuck docs referenced

- Dives functions: https://motherduck.com/docs/sql-reference/motherduck-sql-reference/ai-functions/dives/
- MD_CREATE_DIVE: https://motherduck.com/docs/sql-reference/motherduck-sql-reference/ai-functions/dives/md-create-dive/
- EMBEDDING: https://motherduck.com/docs/sql-reference/motherduck-sql-reference/ai-functions/embedding/
- Creating Visualizations with Dives: https://motherduck.com/docs/key-tasks/ai-and-motherduck/dives/
- Python connection/loading: https://motherduck.com/docs/getting-started/interfaces/client-apis/python/loading-data-into-md/

## Caveats

MotherDuck Dives and AI SQL functions are preview/public-preview features in the docs. The bundle is built against the public docs available when it was created. If an API changes, the most likely adjustment is the Dive creation/update call or the `useSQLQuery` hook shape. The SQL and data model should remain conceptually straightforward.
