#!/usr/bin/env python3
"""Load DuckWorth into MotherDuck and optionally create/update the Dive.

Usage:
  export motherduck_token='...'
  python scripts/generate_duckworth_data.py
  python scripts/load_to_motherduck.py --create-dive

This script requires the duckdb Python package and a MotherDuck account.
It intentionally does not bundle a token because, apparently, publishing secrets is still frowned upon.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Optional


DIVE_TITLE = "DuckWorth"
DIVE_DESCRIPTION = "A semantic sales lens powered by MotherDuck: find products by meaning, measure what they are worth."
DIVE_URL_PREFIX = "https://app.motherduck.com/dives/"
DEFAULT_EMBEDDING_DIMENSIONS = 512
DUCKWORTH_SHARE_URL = "md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68"
DEFAULT_MINIMUM_LIKENESS = 0.75
CUSTOM_SEARCH_SMOKE_MINIMUM_LIKENESS = 0.57
TIGHT_MINIMUM_LIKENESS = 0.78
UMAP_N_NEIGHBORS = 18
UMAP_MIN_DIST = 0.72
UMAP_SPREAD = 4.5
UMAP_RANDOM_STATE = 42
UMAP_REPULSION_STRENGTH = 1.7
UMAP_NEGATIVE_SAMPLE_RATE = 12
UMAP_PROJECTION_METRIC = "l2_normalized_umap_cosine"


def required_resources_for_database(database: str) -> list[dict[str, str]]:
    if database == "duckworth":
        return [{"type": "share", "path": DUCKWORTH_SHARE_URL, "alias": database}]
    return [{"url": f"md:{database}", "alias": database}]


def quote_ident(identifier: str) -> str:
    if not identifier.replace("_", "").isalnum():
        raise ValueError(f"Unsafe identifier: {identifier!r}")
    return '"' + identifier.replace('"', '""') + '"'


def sql_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def db_main(database: str) -> str:
    return f"{quote_ident(database)}.{quote_ident('main')}"


def dive_db_qualifier(database: str) -> str:
    return f"{quote_ident(database)}.{quote_ident('main')}"


def render_dive_content(content: str, database: str) -> str:
    qualifier = dive_db_qualifier(database)
    resource = required_resources_for_database(database)[0]
    if resource.get("type") == "share":
        required_resources = (
            "export const REQUIRED_DATABASES = [\n"
            f'  {{ type: "share", path: "{resource["path"]}", alias: "{database}" }}\n'
            "];"
        )
    else:
        required_resources = f'export const REQUIRED_DATABASES = [{{ url: "md:{database}", alias: "{database}" }}];'
    replacements = {
        '"duckworth"."main"': qualifier,
        'const DB = "duckworth.main";': f"const DB = '{qualifier}';",
        'export const REQUIRED_DATABASES = [{ url: "md:duckworth", alias: "duckworth" }];': required_resources,
        (
            "export const REQUIRED_DATABASES = [\n"
            "  { type: \"share\", path: \"md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68\", alias: \"duckworth\" }\n"
            "];"
        ): required_resources,
    }
    rendered = content
    for old, new in replacements.items():
        rendered = rendered.replace(old, new)
    if rendered == content and qualifier != '"duckworth"."main"':
        raise SystemExit("Could not locate DuckWorth Dive database qualifier in source.")
    return rendered


def dive_url(dive_id: str) -> str:
    return f"{DIVE_URL_PREFIX}{dive_id}"


def read_dive_metadata(metadata_path: Path) -> dict[str, Any]:
    if not metadata_path.exists():
        return {}
    try:
        return json.loads(metadata_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid Dive metadata JSON at {metadata_path}") from exc


def write_dive_metadata(metadata_path: Path, metadata: dict[str, Any]) -> dict[str, Any]:
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


def resolve_target_dive_id(explicit_dive_id: Optional[str], metadata_path: Path, force_new_dive: bool) -> Optional[str]:
    if explicit_dive_id:
        return explicit_dive_id.strip()
    if force_new_dive:
        return None
    metadata_id = str(read_dive_metadata(metadata_path).get("id", "")).strip()
    return metadata_id or None


def connect_to_motherduck(database: str):
    try:
        import duckdb  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("duckdb is not installed. Run: pip install -r requirements.txt") from exc

    token = os.getenv("motherduck_token") or os.getenv("MOTHERDUCK_TOKEN")
    config = {"motherduck_token": token} if token else None
    # Connect to account first so CREATE DATABASE works even if the db does not exist yet.
    if config:
        con = duckdb.connect("md:", config=config)
    else:
        con = duckdb.connect("md:")
    con.execute(f"CREATE DATABASE IF NOT EXISTS {quote_ident(database)}")
    con.execute(f"USE {quote_ident(database)}")
    return con


def connect_to_motherduck_account():
    try:
        import duckdb  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("duckdb is not installed. Run: pip install -r requirements.txt") from exc

    token = os.getenv("motherduck_token") or os.getenv("MOTHERDUCK_TOKEN")
    config = {"motherduck_token": token} if token else None
    return duckdb.connect("md:", config=config) if config else duckdb.connect("md:")


def execute_sql_file(con, path: Path, database: str = "duckworth") -> None:
    sql = path.read_text(encoding="utf-8").replace("duckworth.main", f"{database}.main")
    print(f"Running {path.name}...")
    con.execute(sql)


def is_paid_tier_embedding_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return "paid tier" in text and "embedding" in text or "only available in paid tier" in text


def _tokens(text: str) -> list[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in str(text))
    return [token for token in cleaned.split() if len(token) >= 2]


def _bucket(token: str, dimensions: int) -> int:
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest[:4], "big") % dimensions


def toy_embedding(text: str, dimensions: int = DEFAULT_EMBEDDING_DIMENSIONS) -> list[float]:
    tokens = _tokens(text)
    vector = [0.0] * dimensions
    for token in tokens:
        vector[_bucket(token, dimensions)] += 1.0 + min(len(token), 12) / 12.0
    for left, right in zip(tokens, tokens[1:]):
        vector[_bucket(f"{left}_{right}", dimensions)] += 1.5
    norm = sum(value * value for value in vector) ** 0.5
    if norm == 0:
        return vector
    return [value / norm for value in vector]


def create_toy_embedding_tables(con, data_dir: Path, dimensions: int = DEFAULT_EMBEDDING_DIMENSIONS) -> None:
    try:
        import pandas as pd  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("pandas is not installed. Run with requirements.txt.") from exc

    products = pd.read_csv(data_dir / "synthetic_products.csv")
    examples = pd.read_csv(data_dir / "search_examples.csv")
    if "is_active" in products.columns:
        products = products[products["is_active"].astype(bool)]

    product_embeddings = pd.DataFrame({
        "product_id": products["product_id"].astype(str),
        "search_text": products["search_text"].astype(str),
        "product_embedding": [toy_embedding(text, dimensions) for text in products["search_text"].astype(str)],
    })
    query_embeddings = pd.DataFrame({
        "preset_id": examples["preset_id"].astype(str),
        "label": examples["label"].astype(str),
        "query_text": examples["query_text"].astype(str),
        "default_threshold": examples["default_threshold"].astype(float),
        "query_embedding": [toy_embedding(text, dimensions) for text in examples["query_text"].astype(str)],
    })

    con.register("duckworth_product_embeddings_df", product_embeddings)
    con.register("duckworth_query_embeddings_df", query_embeddings)
    try:
        con.execute(f"""
            CREATE OR REPLACE TABLE product_embeddings AS
            SELECT
              product_id::VARCHAR AS product_id,
              search_text::VARCHAR AS search_text,
              product_embedding::DOUBLE[{dimensions}] AS product_embedding,
              current_timestamp AS embedded_at
            FROM duckworth_product_embeddings_df;
        """)
        con.execute(f"""
            CREATE OR REPLACE TABLE preset_query_embeddings AS
            SELECT
              preset_id::VARCHAR AS preset_id,
              label::VARCHAR AS label,
              query_text::VARCHAR AS query_text,
              default_threshold::DOUBLE AS default_threshold,
              query_embedding::DOUBLE[{dimensions}] AS query_embedding,
              current_timestamp AS embedded_at
            FROM duckworth_query_embeddings_df;
        """)
    finally:
        con.unregister("duckworth_product_embeddings_df")
        con.unregister("duckworth_query_embeddings_df")

    con.execute("""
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
    """)


def _embedding_values(value: Any) -> list[float]:
    if hasattr(value, "values"):
        value = value.values
    return [float(item) for item in value]


def _l2_normalize_matrix(vectors):
    try:
        import numpy as np  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("numpy is required for vector normalization. Run with requirements.txt.") from exc

    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return np.divide(vectors, norms, out=np.zeros_like(vectors), where=norms > 0)


def persist_umap_projection(con) -> None:
    try:
        import numpy as np  # type: ignore
        import pandas as pd  # type: ignore
        import umap  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit("numpy, pandas, and umap-learn are required for UMAP projection. Run with requirements.txt.") from exc

    rows = con.execute(
        """
        SELECT product_id, product_embedding
        FROM product_embeddings
        WHERE product_embedding IS NOT NULL
        ORDER BY product_id;
        """
    ).fetchall()
    if not rows:
        raise SystemExit("Cannot create UMAP projection: product_embeddings has no vectors.")

    product_ids = [str(row[0]) for row in rows]
    vectors = np.asarray([_embedding_values(row[1]) for row in rows], dtype=float)
    unit_vectors = _l2_normalize_matrix(vectors)

    if len(product_ids) < 4 or np.allclose(unit_vectors - unit_vectors[0], 0):
        coords = np.zeros((len(product_ids), 2), dtype=float)
        actual_n_neighbors = None
    else:
        actual_n_neighbors = min(UMAP_N_NEIGHBORS, len(product_ids) - 1)
        reducer = umap.UMAP(
            n_components=2,
            n_neighbors=actual_n_neighbors,
            min_dist=UMAP_MIN_DIST,
            spread=UMAP_SPREAD,
            metric="cosine",
            random_state=UMAP_RANDOM_STATE,
            transform_seed=UMAP_RANDOM_STATE,
            init="random",
            repulsion_strength=UMAP_REPULSION_STRENGTH,
            negative_sample_rate=UMAP_NEGATIVE_SAMPLE_RATE,
        )
        coords = reducer.fit_transform(unit_vectors).astype(float)
        coords = coords - coords.mean(axis=0, keepdims=True)

    projection = pd.DataFrame({
        "product_id": product_ids,
        "x_semantic": coords[:, 0].astype(float),
        "y_semantic": coords[:, 1].astype(float),
        "projection_method": ["umap"] * len(product_ids),
        "projection_component_1_variance": [None] * len(product_ids),
        "projection_component_2_variance": [None] * len(product_ids),
        "projection_n_neighbors": [actual_n_neighbors] * len(product_ids),
        "projection_min_dist": [UMAP_MIN_DIST] * len(product_ids),
        "projection_spread": [UMAP_SPREAD] * len(product_ids),
        "projection_metric": [UMAP_PROJECTION_METRIC] * len(product_ids),
    })

    con.register("duckworth_umap_projection_df", projection)
    try:
        con.execute("""
            CREATE OR REPLACE TABLE product_semantic_projection AS
            SELECT
              product_id::VARCHAR AS product_id,
              x_semantic::DOUBLE AS x_semantic,
              y_semantic::DOUBLE AS y_semantic,
              projection_method::VARCHAR AS projection_method,
              projection_component_1_variance::DOUBLE AS projection_component_1_variance,
              projection_component_2_variance::DOUBLE AS projection_component_2_variance,
              projection_n_neighbors::INTEGER AS projection_n_neighbors,
              projection_min_dist::DOUBLE AS projection_min_dist,
              projection_spread::DOUBLE AS projection_spread,
              projection_metric::VARCHAR AS projection_metric
            FROM duckworth_umap_projection_df;
        """)
    finally:
        con.unregister("duckworth_umap_projection_df")

def create_catalog_views(con) -> None:
    con.execute("""
        CREATE OR REPLACE VIEW product_catalog_ready AS
        SELECT
          p.*,
          t.lifetime_units,
          t.lifetime_revenue,
          t.lifetime_margin,
          t.lifetime_margin_rate,
          proj.x_semantic,
          proj.y_semantic,
          proj.projection_method,
          proj.projection_component_1_variance,
          proj.projection_component_2_variance,
          proj.projection_n_neighbors,
          proj.projection_min_dist,
          proj.projection_spread,
          proj.projection_metric,
          e.embedded_at
        FROM products p
        LEFT JOIN product_totals t USING (product_id)
        LEFT JOIN product_semantic_projection proj USING (product_id)
        LEFT JOIN product_embeddings e USING (product_id);
    """)
    con.execute("""
        CREATE OR REPLACE VIEW duckworth_overview AS
        SELECT
          COUNT(*) AS products,
          COUNT(*) FILTER (WHERE is_active) AS active_products,
          COUNT(DISTINCT product_family) AS product_families,
          (SELECT COUNT(*) FROM sales_line_items) AS sales_line_items,
          (SELECT SUM(revenue) FROM sales_line_items) AS total_revenue,
          (SELECT SUM(margin) FROM sales_line_items) AS total_margin,
          (SELECT MIN(order_date) FROM sales_line_items) AS first_order_date,
          (SELECT MAX(order_date) FROM sales_line_items) AS last_order_date
        FROM products;
    """)


def create_local_marts_and_projection(con, dimensions: int = DEFAULT_EMBEDDING_DIMENSIONS) -> None:
    try:
        import pandas as pd  # type: ignore  # noqa: F401
    except Exception as exc:  # pragma: no cover
        raise SystemExit("pandas is not installed. Run with requirements.txt.") from exc

    con.execute("""
        CREATE OR REPLACE TABLE monthly_product_sales AS
        SELECT
          date_trunc('month', order_date)::DATE AS month,
          product_id,
          region,
          channel,
          SUM(quantity)::INTEGER AS units,
          SUM(revenue)::DOUBLE AS revenue,
          SUM(margin)::DOUBLE AS margin,
          COUNT(DISTINCT order_id)::INTEGER AS orders
        FROM sales_line_items
        GROUP BY 1, 2, 3, 4;
    """)
    con.execute("""
        CREATE OR REPLACE TABLE product_totals AS
        SELECT
          p.product_id,
          SUM(s.quantity)::INTEGER AS lifetime_units,
          SUM(s.revenue)::DOUBLE AS lifetime_revenue,
          SUM(s.margin)::DOUBLE AS lifetime_margin,
          SUM(s.margin) / NULLIF(SUM(s.revenue), 0) AS lifetime_margin_rate
        FROM products p
        LEFT JOIN sales_line_items s USING (product_id)
          GROUP BY p.product_id;
    """)

    persist_umap_projection(con)
    create_catalog_views(con)


def create_toy_resolved_query_macro(con, database: str) -> None:
    db = db_main(database)
    con.execute(f"""
        CREATE OR REPLACE MACRO resolved_query_embedding(p_preset_id, p_query_text) AS TABLE (
          SELECT
            query_embedding,
            label AS query_label,
            query_text AS effective_query_text,
            default_threshold
          FROM {db}.preset_query_embeddings
          WHERE p_preset_id IS NOT NULL
            AND preset_id = p_preset_id
          LIMIT 1
        );
    """)


def create_toy_scoring_macro(con, database: str) -> None:
    db = db_main(database)
    con.execute(f"""
        CREATE OR REPLACE MACRO semantic_product_scores(p_preset_id, p_query_text) AS TABLE (
          WITH q AS (
            SELECT query_embedding, query_label, effective_query_text, default_threshold
            FROM {db}.resolved_query_embedding(p_preset_id, p_query_text)
          )
          SELECT
            p.product_id,
            p.sku,
            p.product_name,
            p.product_category,
            p.product_family,
            p.brand,
            p.price,
            p.product_description,
            p.search_text,
            p.seasonality_profile,
            proj.x_semantic,
            proj.y_semantic,
            q.query_label,
            q.effective_query_text,
            q.default_threshold,
            array_cosine_similarity(e.product_embedding, q.query_embedding)::DOUBLE AS similarity
          FROM {db}.product_embeddings e
          JOIN {db}.products p USING (product_id)
          LEFT JOIN {db}.product_semantic_projection proj USING (product_id)
          CROSS JOIN q
          WHERE e.product_embedding IS NOT NULL
        );
    """)


def create_toy_embedding_pipeline(con, data_dir: Path, sql_dir: Path, database: str) -> None:
    print("Creating toy local embeddings for offline tests. Do not use this mode for final semantic deployment.")
    create_toy_embedding_tables(con, data_dir)
    create_local_marts_and_projection(con)
    execute_sql_file(con, sql_dir / "04_create_macros.sql", database)
    create_toy_resolved_query_macro(con, database)
    create_toy_scoring_macro(con, database)


def refresh_preset_embedding_metadata(con) -> None:
    con.execute("""
        UPDATE preset_query_embeddings AS p
        SET
          label = s.label,
          query_text = s.query_text,
          default_threshold = s.default_threshold
        FROM search_examples AS s
        WHERE p.preset_id = s.preset_id;
    """)


def create_embedding_pipeline(con, data_dir: Path, sql_dir: Path, database: str, embedding_mode: str) -> None:
    if embedding_mode == "toy-local":
        create_toy_embedding_pipeline(con, data_dir, sql_dir, database)
        return

    if embedding_mode == "existing":
        validate_existing_embedding_contract(con, database)
        refresh_preset_embedding_metadata(con)
        execute_sql_file(con, sql_dir / "03_create_marts.sql", database)
        persist_umap_projection(con)
        create_catalog_views(con)
        execute_sql_file(con, sql_dir / "04_create_macros.sql", database)
        return

    try:
        execute_sql_file(con, sql_dir / "02_create_embeddings.sql", database)
        execute_sql_file(con, sql_dir / "03_create_marts.sql", database)
        persist_umap_projection(con)
        create_catalog_views(con)
        execute_sql_file(con, sql_dir / "04_create_macros.sql", database)
    except Exception as exc:
        if is_paid_tier_embedding_error(exc):
            raise SystemExit(
                "MotherDuck embedding() is unavailable on this account tier. "
                "Use --embedding-mode existing with already-persisted real embeddings, "
                "or rerun on an account where embedding() is enabled."
            ) from exc
        raise


def ensure_embedding_mode_can_create_dive(embedding_mode: str, allow_toy_embeddings: bool) -> None:
    if embedding_mode == "toy-local" and not allow_toy_embeddings:
        raise SystemExit(
            "Refusing to create or update a Dive with toy-local embeddings. "
            "Use --embedding-mode existing or motherduck for real semantic similarity, "
            "or pass --allow-toy-embeddings for local-only experiments."
        )


def load_csv_tables(con, data_dir: Path) -> None:
    products = (data_dir / "synthetic_products.csv").resolve()
    sales = (data_dir / "synthetic_sales_line_items.csv").resolve()
    examples = (data_dir / "search_examples.csv").resolve()
    dictionary = (data_dir / "data_dictionary.csv").resolve()
    missing = [p for p in [products, sales, examples, dictionary] if not p.exists()]
    if missing:
        raise SystemExit("Missing data files. Run scripts/generate_duckworth_data.py first. Missing: " + ", ".join(map(str, missing)))

    print("Loading CSVs into MotherDuck tables...")
    con.execute(f"""
        CREATE OR REPLACE TABLE products AS
        SELECT * FROM read_csv_auto({sql_literal(products.as_posix())}, header = true, sample_size = -1);
    """)
    con.execute(f"""
        CREATE OR REPLACE TABLE sales_line_items AS
        SELECT * FROM read_csv_auto({sql_literal(sales.as_posix())}, header = true, sample_size = -1);
    """)
    con.execute(f"""
        CREATE OR REPLACE TABLE search_examples AS
        SELECT * FROM read_csv_auto({sql_literal(examples.as_posix())}, header = true, sample_size = -1);
    """)
    con.execute(f"""
        CREATE OR REPLACE TABLE data_dictionary AS
        SELECT * FROM read_csv_auto({sql_literal(dictionary.as_posix())}, header = true, sample_size = -1);
    """)

    # Stronger typing after CSV load. DuckDB's read_csv_auto is good, but explicit casts keep the demo tidy.
    con.execute("""
        CREATE OR REPLACE TABLE products AS
        SELECT
          product_id::VARCHAR AS product_id,
          sku::VARCHAR AS sku,
          product_name::VARCHAR AS product_name,
          product_category::VARCHAR AS product_category,
          product_family::VARCHAR AS product_family,
          product_description::VARCHAR AS product_description,
          brand::VARCHAR AS brand,
          price::DOUBLE AS price,
          unit_cost::DOUBLE AS unit_cost,
          margin_rate::DOUBLE AS margin_rate,
          launch_date::DATE AS launch_date,
          is_active::BOOLEAN AS is_active,
          seasonality_profile::VARCHAR AS seasonality_profile,
          base_demand::DOUBLE AS base_demand,
          popularity_factor::DOUBLE AS popularity_factor,
          search_text::VARCHAR AS search_text
        FROM products;
    """)
    con.execute("""
        CREATE OR REPLACE TABLE sales_line_items AS
        SELECT
          order_id::VARCHAR AS order_id,
          line_id::VARCHAR AS line_id,
          order_date::DATE AS order_date,
          product_id::VARCHAR AS product_id,
          quantity::INTEGER AS quantity,
          unit_price::DOUBLE AS unit_price,
          unit_cost::DOUBLE AS unit_cost,
          revenue::DOUBLE AS revenue,
          cost::DOUBLE AS cost,
          margin::DOUBLE AS margin,
          region::VARCHAR AS region,
          channel::VARCHAR AS channel,
          customer_segment::VARCHAR AS customer_segment
        FROM sales_line_items;
    """)
    con.execute("""
        CREATE OR REPLACE TABLE search_examples AS
        SELECT
          preset_id::VARCHAR AS preset_id,
          label::VARCHAR AS label,
          query_text::VARCHAR AS query_text,
          default_threshold::DOUBLE AS default_threshold
        FROM search_examples;
    """)


def _single_row(rows: list[tuple[Any, ...]], context: str) -> tuple[Any, ...]:
    if not rows:
        raise SystemExit(f"{context} returned no rows.")
    return rows[0]


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def _average_zero_fraction(rows: list[tuple[Any, ...]]) -> float:
    zero_fractions: list[float] = []
    for (embedding,) in rows:
        values = _embedding_values(embedding)
        if not values:
            continue
        zero_count = sum(1 for value in values if abs(value) < 1e-12)
        zero_fractions.append(zero_count / len(values))
    if not zero_fractions:
        return 1.0
    return sum(zero_fractions) / len(zero_fractions)


def validate_existing_embedding_contract(con, database: str = "duckworth") -> None:
    db = db_main(database)
    active_products, embedded_products, missing_products = _single_row(
        con.execute(
            f"""
            SELECT
              (SELECT COUNT(*) FROM {db}.products WHERE is_active = true) AS active_products,
              (SELECT COUNT(DISTINCT product_id) FROM {db}.product_embeddings) AS embedded_products,
              (
                SELECT COUNT(*)
                FROM {db}.products p
                LEFT JOIN {db}.product_embeddings e USING (product_id)
                WHERE p.is_active = true
                  AND e.product_id IS NULL
              ) AS missing_products;
            """
        ).fetchall(),
        "existing product embedding parity",
    )
    _require(int(active_products) > 0, "Cannot reuse existing embeddings: products has no active rows.")
    _require(int(embedded_products) >= int(active_products), "Cannot reuse existing embeddings: product_embeddings is missing active products.")
    _require(int(missing_products) == 0, f"Cannot reuse existing embeddings: {missing_products} active products lack vectors.")

    preset_count, query_count, missing_presets = _single_row(
        con.execute(
            f"""
            SELECT
              (SELECT COUNT(*) FROM {db}.search_examples) AS preset_count,
              (SELECT COUNT(DISTINCT preset_id) FROM {db}.preset_query_embeddings) AS query_count,
              (
                SELECT COUNT(*)
                FROM {db}.search_examples s
                LEFT JOIN {db}.preset_query_embeddings q USING (preset_id)
                WHERE q.preset_id IS NULL
              ) AS missing_presets;
            """
        ).fetchall(),
        "existing preset embedding parity",
    )
    _require(int(preset_count) > 0, "Cannot reuse existing embeddings: search_examples has no presets.")
    _require(int(query_count) >= int(preset_count), "Cannot reuse existing embeddings: preset_query_embeddings is missing presets.")
    _require(int(missing_presets) == 0, f"Cannot reuse existing embeddings: {missing_presets} presets lack vectors.")

    product_samples = con.execute(
        f"""
        SELECT product_embedding
        FROM {db}.product_embeddings
        WHERE product_embedding IS NOT NULL
        ORDER BY product_id
        LIMIT 24;
        """
    ).fetchall()
    query_samples = con.execute(
        f"""
        SELECT query_embedding
        FROM {db}.preset_query_embeddings
        WHERE query_embedding IS NOT NULL
        ORDER BY preset_id
        LIMIT 8;
        """
    ).fetchall()
    product_zero_fraction = _average_zero_fraction(product_samples)
    query_zero_fraction = _average_zero_fraction(query_samples)
    _require(
        product_zero_fraction < 0.50 and query_zero_fraction < 0.50,
        "Cannot reuse existing embeddings: vectors look sparse/toy-local rather than dense MotherDuck embedding() output.",
    )


def validate_share_backed_resource(database: str = "duckworth", share_url: str = DUCKWORTH_SHARE_URL) -> None:
    if database != "duckworth":
        return
    con = connect_to_motherduck_account()
    alias = f"duckworth_share_check_{os.getpid()}"
    try:
        con.execute(f"ATTACH {sql_literal(share_url)} AS {quote_ident(alias)};")
        db = db_main(alias)
        rows = con.execute(
            f"""
            SELECT
              (SELECT COUNT(*) FROM {db}.product_embeddings) AS product_embeddings,
              (SELECT COUNT(*) FROM {db}.preset_query_embeddings) AS preset_query_embeddings,
              (SELECT COUNT(*) FROM {db}.product_semantic_projection) AS projected_products,
              (SELECT COUNT(*) FROM {db}.semantic_product_search(
                'baby_bath',
                'cute duck gifts for baby bath time',
                {DEFAULT_MINIMUM_LIKENESS},
                DATE '2025-01-01',
                DATE '2026-05-01',
                'all',
                'all'
              )) AS search_rows;
            """
        ).fetchall()
        product_embeddings, preset_query_embeddings, projected_products, search_rows = _single_row(rows, "share-backed resource smoke")
        _require(int(product_embeddings) > 0, "Share-backed validation found no product embeddings.")
        _require(int(preset_query_embeddings) > 0, "Share-backed validation found no preset query embeddings.")
        _require(int(projected_products) > 0, "Share-backed validation found no product projection rows.")
        _require(int(search_rows) > 0, "Share-backed validation found no semantic product search rows.")
        print(
            "  share resource: "
            f"products={product_embeddings}, presets={preset_query_embeddings}, "
            f"projection={projected_products}, search_rows={search_rows}"
        )
    except Exception as exc:
        raise SystemExit(f"Share-backed validation failed for {share_url}: {exc}") from exc
    finally:
        try:
            con.execute(f"DETACH {quote_ident(alias)};")
        except Exception:
            pass
        con.close()


def run_smoke_checks(con, database: str = "duckworth", allow_custom_search_skip: bool = False) -> None:
    db = db_main(database)
    print("Running DuckWorth readiness smoke checks...")

    embedding_rows = con.execute(
        f"""
        SELECT table_name, rows_total, null_embeddings
        FROM {db}.embedding_health
        ORDER BY table_name;
        """
    ).fetchall()
    _require(bool(embedding_rows), "embedding_health returned no rows.")
    for table_name, rows_total, null_embeddings in embedding_rows:
        _require(int(rows_total) > 0, f"{table_name} has no embedding rows.")
        _require(int(null_embeddings) == 0, f"{table_name} has {null_embeddings} null embeddings.")
    print(f"  embedding_health: {embedding_rows}")

    projection = _single_row(
        con.execute(
            f"""
            SELECT
              COUNT(*) AS projected_products,
              MIN(projection_method) AS projection_method,
              MIN(x_semantic) AS min_x,
              MAX(x_semantic) AS max_x,
              MIN(y_semantic) AS min_y,
              MAX(y_semantic) AS max_y,
              MIN(projection_metric) AS projection_metric,
              MIN(projection_n_neighbors) AS projection_n_neighbors,
              MIN(projection_min_dist) AS projection_min_dist,
              MIN(projection_spread) AS projection_spread
            FROM {db}.product_semantic_projection;
            """
        ).fetchall(),
        "product_semantic_projection",
    )
    _require(int(projection[0]) > 0, "product_semantic_projection has no rows.")
    _require(str(projection[1]) == "umap", "product_semantic_projection is not using UMAP.")
    _require(str(projection[6]) == UMAP_PROJECTION_METRIC, "UMAP projection is not using L2-normalized cosine metadata.")
    _require(projection[7] is not None and int(projection[7]) >= 2, "UMAP projection is missing n_neighbors metadata.")
    _require(projection[8] is not None and abs(float(projection[8]) - UMAP_MIN_DIST) < 1e-9, "UMAP projection is missing min_dist metadata.")
    _require(projection[9] is not None and abs(float(projection[9]) - UMAP_SPREAD) < 1e-9, "UMAP projection is missing spread metadata.")
    if int(projection[0]) > 1:
        _require(float(projection[2]) < float(projection[3]), "UMAP x coordinate has no spread.")
        _require(float(projection[4]) < float(projection[5]), "UMAP y coordinate has no spread.")
    print(f"  projection: method={projection[1]}, metric={projection[6]}, rows={projection[0]}")

    overview = _single_row(
        con.execute(
            f"""
            SELECT products, active_products, product_families, sales_line_items, total_revenue, total_margin
            FROM {db}.duckworth_overview;
            """
        ).fetchall(),
        "duckworth_overview",
    )
    products, active_products, product_families, sales_line_items, total_revenue, total_margin = overview
    _require(int(products) > 0, "duckworth_overview reports zero products.")
    _require(int(active_products) > 0, "duckworth_overview reports zero active products.")
    _require(int(product_families) >= 3, "duckworth_overview reports too few product families.")
    _require(int(sales_line_items) > 0, "duckworth_overview reports zero sales rows.")
    _require(float(total_revenue) > 0, "duckworth_overview reports zero revenue.")
    _require(float(total_margin) > 0, "duckworth_overview reports zero margin.")
    print(f"  overview: products={products:,}, sales_rows={sales_line_items:,}, revenue=${float(total_revenue):,.2f}")

    default_kpi = _single_row(
        con.execute(
            f"""
            SELECT selected_products, units, revenue, margin, margin_rate, avg_similarity, family_count, top_product_revenue
            FROM {db}.semantic_shelf_kpis(
              'baby_bath',
              'cute duck gifts for baby bath time',
              {DEFAULT_MINIMUM_LIKENESS},
              DATE '2025-01-01',
              DATE '2026-05-01',
              'all',
              'all'
            );
            """
        ).fetchall(),
        "semantic_shelf_kpis default preset",
    )
    _require(int(default_kpi[0]) > 0, "Default preset selected zero products.")
    _require(float(default_kpi[2]) > 0, "Default preset produced zero revenue.")
    _require(float(default_kpi[5]) > 0, "Default preset produced zero average similarity.")
    print(f"  default KPI: selected={default_kpi[0]}, revenue=${float(default_kpi[2]):,.2f}, avg_similarity={float(default_kpi[5]):.3f}")

    score_range = _single_row(
        con.execute(
            f"""
            SELECT MIN(similarity), MAX(similarity)
            FROM {db}.semantic_product_scores(
              'baby_bath',
              'cute duck gifts for baby bath time'
            );
            """
        ).fetchall(),
        "semantic_product_scores raw similarity range",
    )
    _require(float(score_range[0]) >= -1.000001, "Raw cosine similarity fell below -1.")
    _require(float(score_range[1]) <= 1.000001, "Raw cosine similarity exceeded 1.")
    print(f"  raw similarity range: min={float(score_range[0]):.3f}, max={float(score_range[1]):.3f}")

    preset_rows = con.execute(
        f"""
        SELECT product_id, product_name, shelf_status, similarity, revenue
        FROM {db}.semantic_product_search(
          'peking',
          'Peking duck dinner products sauce pancake kit and servingware',
          {DEFAULT_MINIMUM_LIKENESS},
          DATE '2025-01-01',
          DATE '2026-05-01',
          'all',
          'all'
        )
        LIMIT 5;
        """
    ).fetchall()
    _require(bool(preset_rows), "Preset semantic product search returned no rows.")
    print(f"  preset search rows: {len(preset_rows)}")

    try:
        custom_rows = con.execute(
            f"""
            SELECT product_id, product_name, shelf_status, similarity, revenue
            FROM {db}.semantic_product_search(
              NULL,
              'duck kitchen gifts mugs cookie cutters aprons and tea towels',
              {CUSTOM_SEARCH_SMOKE_MINIMUM_LIKENESS},
              DATE '2025-01-01',
              DATE '2026-05-01',
              'all',
              'all'
            )
            LIMIT 5;
            """
        ).fetchall()
    except Exception as exc:
        if is_paid_tier_embedding_error(exc) or "embedding" in str(exc).lower():
            message = "Custom semantic search requires MotherDuck embedding() for runtime text, but embedding() is unavailable."
            if allow_custom_search_skip:
                print(f"  custom search skipped: {message}")
                custom_rows = []
            else:
                raise SystemExit(message) from exc
        else:
            raise
    else:
        _require(bool(custom_rows), "Custom semantic product search returned no rows.")
        print(f"  custom search rows: {len(custom_rows)}")

    filtered_kpi = _single_row(
        con.execute(
            f"""
            SELECT selected_products, units, revenue, margin, margin_rate, avg_similarity, family_count, top_product_revenue
            FROM {db}.semantic_shelf_kpis(
              'baby_bath',
              'cute duck gifts for baby bath time',
              {DEFAULT_MINIMUM_LIKENESS},
              DATE '2025-01-01',
              DATE '2026-05-01',
              'West',
              'web'
            );
            """
        ).fetchall(),
        "semantic_shelf_kpis region/channel filter",
    )
    _require(int(filtered_kpi[0]) >= 0, "Region/channel filtered KPI did not return a count.")
    print(f"  filtered KPI: selected={filtered_kpi[0]}, revenue=${float(filtered_kpi[2]):,.2f}")

    broad_kpi = _single_row(
        con.execute(
            f"""
            SELECT selected_products, revenue
            FROM {db}.semantic_shelf_kpis(
              'baby_bath',
              'cute duck gifts for baby bath time',
              {DEFAULT_MINIMUM_LIKENESS},
              DATE '2025-01-01',
              DATE '2026-05-01',
              'all',
              'all'
            );
            """
        ).fetchall(),
        "semantic_shelf_kpis broad threshold",
    )
    tight_kpi = _single_row(
        con.execute(
            f"""
            SELECT selected_products, revenue
            FROM {db}.semantic_shelf_kpis(
              'baby_bath',
              'cute duck gifts for baby bath time',
              {TIGHT_MINIMUM_LIKENESS},
              DATE '2025-01-01',
              DATE '2026-05-01',
              'all',
              'all'
            );
            """
        ).fetchall(),
        "semantic_shelf_kpis tight threshold",
    )
    _require(int(broad_kpi[0]) > int(tight_kpi[0]), "Threshold smoke did not narrow selected product count.")
    _require(float(broad_kpi[1]) != float(tight_kpi[1]), "Threshold smoke did not change revenue.")
    print(f"  threshold smoke: broad={broad_kpi[0]} products, tight={tight_kpi[0]} products")

    comparison_rows = con.execute(
        f"""
        SELECT method, products, units, revenue, margin
        FROM {db}.keyword_vs_semantic(
          'baby_bath',
          'cute duck gifts for baby bath time',
          'duck',
          {DEFAULT_MINIMUM_LIKENESS},
          DATE '2025-01-01',
          DATE '2026-05-01',
          'all',
          'all'
        );
        """
    ).fetchall()
    methods = {row[0] for row in comparison_rows}
    _require({"semantic", "keyword"}.issubset(methods), "keyword_vs_semantic did not return both methods.")
    print(f"  keyword_vs_semantic: {comparison_rows}")
    print("DuckWorth smoke checks complete.")


def create_or_update_dive(
    con,
    dive_path: Path,
    dive_id: Optional[str],
    database: str = "duckworth",
    metadata_path: Optional[Path] = None,
    force_new_dive: bool = False,
) -> dict[str, Any]:
    content = render_dive_content(dive_path.read_text(encoding="utf-8"), database)
    metadata_path = metadata_path or dive_path.with_name("dive_metadata.json")
    required_resources = required_resources_for_database(database)
    if force_new_dive:
        dive_id = None
    if dive_id:
        print(f"Updating existing Dive {dive_id}...")
        result = con.execute(
            """
            SELECT version, created_at
            FROM MD_UPDATE_DIVE_CONTENT(
              id = CAST(? AS UUID),
              content = ?,
              description = ?,
              api_version = 1
            );
            """,
            [dive_id, content, "DuckWorth Dive update from project bundle"],
        ).fetchall()
        row = _single_row(result, "MD_UPDATE_DIVE_CONTENT")
        existing = read_dive_metadata(metadata_path)
        metadata = {
            "id": dive_id,
            "url": dive_url(dive_id),
            "title": existing.get("title", DIVE_TITLE),
            "description": existing.get("description", DIVE_DESCRIPTION),
            "database": database,
            "current_version": int(row[0]),
            "created_at": existing.get("created_at", str(row[1])),
            "updated_at": str(row[1]),
            "requiredResources": required_resources,
        }
    else:
        print("Creating new DuckWorth Dive...")
        result = con.execute(
            """
            SELECT id, title, description, current_version, created_at
            FROM MD_CREATE_DIVE(
              title = ?,
              description = ?,
              content = ?,
              api_version = 1
            );
            """,
            [
                DIVE_TITLE,
                DIVE_DESCRIPTION,
                content,
            ],
        ).fetchall()
        row = _single_row(result, "MD_CREATE_DIVE")
        dive_id = str(row[0])
        metadata = {
            "id": dive_id,
            "url": dive_url(dive_id),
            "title": str(row[1]),
            "description": str(row[2]),
            "database": database,
            "current_version": int(row[3]),
            "created_at": str(row[4]),
            "requiredResources": required_resources,
        }
    write_dive_metadata(metadata_path, metadata)
    print("Dive function result:")
    for row in result:
        print(row)
    print(f"Dive URL: {metadata['url']}")
    print(f"Wrote metadata: {metadata_path}")
    return metadata


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Load DuckWorth to MotherDuck.")
    parser.add_argument("--database", default="duckworth", help="MotherDuck database name")
    parser.add_argument("--data-dir", type=Path, default=root / "data")
    parser.add_argument("--sql-dir", type=Path, default=root / "sql")
    parser.add_argument("--dive", type=Path, default=root / "dive" / "DuckWorthDive.jsx")
    parser.add_argument("--metadata", type=Path, default=root / "dive" / "dive_metadata.json")
    parser.add_argument("--skip-embeddings", action="store_true", help="Load tables but skip embedding/mart SQL")
    parser.add_argument(
        "--embedding-mode",
        choices=("existing", "motherduck", "toy-local"),
        default="existing",
        help="Use existing persisted embeddings, create embeddings with MotherDuck embedding(), or run toy local embeddings for offline tests",
    )
    parser.add_argument("--allow-toy-embeddings", action="store_true", help="Allow creating/updating a Dive when --embedding-mode toy-local is selected")
    parser.add_argument("--allow-custom-search-skip", action="store_true", help="Allow final smoke to skip custom text search when embedding() is unavailable")
    parser.add_argument("--skip-share-validation", action="store_true", help="Skip clean-session validation of the share-backed Dive resource after deploy")
    parser.add_argument("--smoke-only", action="store_true", help="Run readiness smoke checks against an already-loaded MotherDuck database")
    parser.add_argument("--create-dive", action="store_true", help="Create a new DuckWorth Dive")
    parser.add_argument("--force-new-dive", action="store_true", help="Ignore metadata and create a fresh Dive when --create-dive is used")
    parser.add_argument("--dive-id", default=None, help="Update an existing Dive UUID instead of creating a new one")
    args = parser.parse_args()

    if args.force_new_dive and args.dive_id:
        raise SystemExit("--force-new-dive cannot be combined with --dive-id.")
    if args.create_dive or args.dive_id:
        ensure_embedding_mode_can_create_dive(args.embedding_mode, args.allow_toy_embeddings)

    con = connect_to_motherduck(args.database)
    try:
        if args.smoke_only:
            run_smoke_checks(con, args.database, allow_custom_search_skip=args.allow_custom_search_skip)
            print("DuckWorth smoke-only run complete.")
            return

        load_csv_tables(con, args.data_dir)
        if not args.skip_embeddings:
            create_embedding_pipeline(con, args.data_dir, args.sql_dir, args.database, args.embedding_mode)
            run_smoke_checks(con, args.database, allow_custom_search_skip=args.allow_custom_search_skip)
        if args.create_dive or args.dive_id:
            target_dive_id = resolve_target_dive_id(args.dive_id, args.metadata, args.force_new_dive)
            metadata = create_or_update_dive(
                con,
                args.dive,
                target_dive_id,
                args.database,
                metadata_path=args.metadata,
                force_new_dive=args.force_new_dive,
            )
            if not args.skip_share_validation and metadata.get("requiredResources"):
                validate_share_backed_resource(args.database)
        print("DuckWorth load complete. Tiny triumphant quack.")
    finally:
        con.close()


if __name__ == "__main__":
    main()
