import importlib.util
import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "load_to_motherduck.py"
DATA = ROOT / "data"
SQL = ROOT / "sql"
SPEC = importlib.util.spec_from_file_location("load_to_motherduck", MODULE_PATH)
load_to_motherduck = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(load_to_motherduck)


class FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0] if self.rows else None


class FakeConnection:
    def __init__(self):
        self.calls = []

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        if "MD_CREATE_DIVE" in sql:
            return FakeResult([
                (
                    "11111111-1111-4111-8111-111111111111",
                    "DuckWorth",
                    "A semantic sales lens powered by MotherDuck: find products by meaning, measure what they are worth.",
                    1,
                    "2026-06-17 12:00:00+00",
                )
            ])
        if "MD_UPDATE_DIVE_CONTENT" in sql:
            return FakeResult([(2, "2026-06-17 12:05:00+00")])
        if "embedding_health" in sql:
            return FakeResult([("product_embeddings", 420, 0), ("preset_query_embeddings", 8, 0)])
        if "product_semantic_projection" in sql:
            return FakeResult([(404, "umap", -4.8, 5.9, -3.7, 4.6, "l2_normalized_umap_cosine", 18, 0.72, 4.5)])
        if "duckworth_overview" in sql:
            return FakeResult([(420, 410, 10, 47578, 1953538.76, 943407.17)])
        if "semantic_shelf_kpis" in sql and "SELECT selected_products, revenue" in sql and "0.75" in sql:
            return FakeResult([(18, 112900.0)])
        if "semantic_shelf_kpis" in sql and "SELECT selected_products, revenue" in sql and "0.78" in sql:
            return FakeResult([(12, 12345.0)])
        if "semantic_shelf_kpis" in sql:
            return FakeResult([(12, 900, 12345.0, 6789.0, 0.55, 0.71, 3, 1200.0)])
        if "semantic_product_scores" in sql:
            return FakeResult([(0.12, 0.86)])
        if "semantic_product_search" in sql:
            return FakeResult([("DW0001", "Duck Hooded Baby Towel", "included", 0.73, 1234.0)])
        if "keyword_vs_semantic" in sql:
            return FakeResult([("semantic", 12, 900, 12345.0, 6789.0), ("keyword", 420, 5000, 98765.0, 3333.0)])
        return FakeResult([(1,)])


class CustomEmbeddingFailureConnection(FakeConnection):
    def execute(self, sql, params=None):
        if "semantic_product_search" in sql and "NULL," in sql:
            raise RuntimeError("embedding() is unavailable")
        return super().execute(sql, params)


class PipelineConnection:
    def __init__(self):
        self.calls = []

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        return FakeResult([(1,)])


def test_create_new_dive_writes_metadata(tmp_path):
    dive_path = tmp_path / "DuckWorthDive.jsx"
    dive_path.write_text(
        'export const REQUIRED_DATABASES = [\n'
        '  { type: "share", path: "md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68", alias: "duckworth" }\n'
        '];\n'
        'const productSql = `SELECT * FROM "duckworth"."main".semantic_product_search(${args});`;\n'
        "export default function Dive() { return null; }\n",
        encoding="utf-8",
    )
    metadata_path = tmp_path / "dive_metadata.json"
    con = FakeConnection()

    metadata = load_to_motherduck.create_or_update_dive(
        con,
        dive_path,
        dive_id=None,
        database="duckworth_stage",
        metadata_path=metadata_path,
        force_new_dive=True,
    )

    saved = json.loads(metadata_path.read_text(encoding="utf-8"))
    assert metadata == saved
    assert saved["id"] == "11111111-1111-4111-8111-111111111111"
    assert saved["url"] == "https://app.motherduck.com/dives/11111111-1111-4111-8111-111111111111"
    assert saved["title"] == "DuckWorth"
    assert saved["database"] == "duckworth_stage"
    assert saved["current_version"] == 1
    assert saved["requiredResources"] == [{"url": "md:duckworth_stage", "alias": "duckworth_stage"}]
    create_sql, create_params = con.calls[0]
    assert "MD_CREATE_DIVE" in create_sql
    assert 'SELECT * FROM "duckworth_stage"."main".semantic_product_search' in create_params[2]
    assert 'export const REQUIRED_DATABASES = [{ url: "md:duckworth_stage", alias: "duckworth_stage" }];' in create_params[2]


def test_dive_content_rewrite_accepts_legacy_unquoted_qualifier(tmp_path):
    dive_path = tmp_path / "DuckWorthDive.jsx"
    dive_path.write_text(
        'export const REQUIRED_DATABASES = [{ url: "md:duckworth", alias: "duckworth" }];\n'
        'const DB = "duckworth.main";\n'
        "export default function Dive() { return null; }\n",
        encoding="utf-8",
    )
    metadata_path = tmp_path / "dive_metadata.json"
    con = FakeConnection()

    load_to_motherduck.create_or_update_dive(
        con,
        dive_path,
        dive_id=None,
        database="duckworth_stage",
        metadata_path=metadata_path,
        force_new_dive=True,
    )

    _, create_params = con.calls[0]
    assert 'const DB = \'"duckworth_stage"."main"\';' in create_params[2]
    assert 'export const REQUIRED_DATABASES = [{ url: "md:duckworth_stage", alias: "duckworth_stage" }];' in create_params[2]


def test_default_duckworth_dive_metadata_uses_share_resource(tmp_path):
    dive_path = tmp_path / "DuckWorthDive.jsx"
    dive_path.write_text(
        'export const REQUIRED_DATABASES = [\n'
        '  { type: "share", path: "md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68", alias: "duckworth" }\n'
        '];\n'
        'const productSql = `SELECT * FROM "duckworth"."main".semantic_product_search(${args});`;\n'
        "export default function Dive() { return null; }\n",
        encoding="utf-8",
    )
    metadata_path = tmp_path / "dive_metadata.json"
    con = FakeConnection()

    metadata = load_to_motherduck.create_or_update_dive(
        con,
        dive_path,
        dive_id="11111111-1111-4111-8111-111111111111",
        database="duckworth",
        metadata_path=metadata_path,
    )

    assert metadata["requiredResources"] == [
        {
            "type": "share",
            "path": "md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68",
            "alias": "duckworth",
        }
    ]


def test_resolve_target_dive_id_prefers_explicit_then_metadata_unless_forced(tmp_path):
    metadata_path = tmp_path / "dive_metadata.json"
    metadata_path.write_text(json.dumps({"id": "22222222-2222-4222-8222-222222222222"}), encoding="utf-8")

    assert load_to_motherduck.resolve_target_dive_id(
        explicit_dive_id="33333333-3333-4333-8333-333333333333",
        metadata_path=metadata_path,
        force_new_dive=False,
    ) == "33333333-3333-4333-8333-333333333333"
    assert load_to_motherduck.resolve_target_dive_id(
        explicit_dive_id=None,
        metadata_path=metadata_path,
        force_new_dive=False,
    ) == "22222222-2222-4222-8222-222222222222"
    assert load_to_motherduck.resolve_target_dive_id(
        explicit_dive_id=None,
        metadata_path=metadata_path,
        force_new_dive=True,
    ) is None


def test_run_smoke_checks_executes_core_readiness_queries(capsys, monkeypatch):
    token = "mdt_secret_should_not_appear"
    monkeypatch.setenv("motherduck_token", token)
    con = FakeConnection()

    load_to_motherduck.run_smoke_checks(con, "duckworth")

    output = capsys.readouterr().out
    assert token not in output
    executed_sql = "\n".join(sql for sql, _ in con.calls)
    assert "embedding_health" in executed_sql
    assert "duckworth_overview" in executed_sql
    assert "semantic_shelf_kpis" in executed_sql
    assert "semantic_product_search" in executed_sql
    assert "keyword_vs_semantic" in executed_sql


def test_run_smoke_checks_fails_custom_search_unless_explicitly_allowed(capsys):
    con = CustomEmbeddingFailureConnection()
    try:
        load_to_motherduck.run_smoke_checks(con, "duckworth")
    except SystemExit as exc:
        assert "Custom semantic search requires MotherDuck embedding()" in str(exc)
    else:
        raise AssertionError("custom search failure should block final smoke by default")

    load_to_motherduck.run_smoke_checks(CustomEmbeddingFailureConnection(), "duckworth", allow_custom_search_skip=True)
    assert "custom search skipped" in capsys.readouterr().out


def test_paid_tier_embedding_error_is_detected():
    exc = RuntimeError("MDExternalException: The function you called is only available in Paid Tier.")
    assert load_to_motherduck.is_paid_tier_embedding_error(exc)
    assert not load_to_motherduck.is_paid_tier_embedding_error(RuntimeError("syntax error"))


def test_create_toy_embeddings_uses_fixed_size_arrays(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    pd.DataFrame([
        {
            "product_id": "DW1",
            "search_text": "Duck bath toy for toddlers",
            "is_active": True,
        }
    ]).to_csv(data_dir / "synthetic_products.csv", index=False)
    pd.DataFrame([
        {
            "preset_id": "baby_bath",
            "label": "Baby bath gifts",
            "query_text": "cute duck gifts for baby bath time",
            "default_threshold": 0.22,
        }
    ]).to_csv(data_dir / "search_examples.csv", index=False)
    con = duckdb.connect()

    load_to_motherduck.create_toy_embedding_tables(con, data_dir, dimensions=8)

    product_type = con.execute("SELECT typeof(product_embedding) FROM product_embeddings").fetchone()[0]
    query_type = con.execute("SELECT typeof(query_embedding) FROM preset_query_embeddings").fetchone()[0]
    similarity = con.execute(
        """
        SELECT array_cosine_similarity(product_embedding, query_embedding)
        FROM product_embeddings
        CROSS JOIN preset_query_embeddings;
        """
    ).fetchone()[0]
    assert product_type == "DOUBLE[8]"
    assert query_type == "DOUBLE[8]"
    assert similarity > 0


def test_create_local_marts_builds_overview_view(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    pd.DataFrame([
        {
            "product_id": "DW1",
            "search_text": "Duck bath toy for toddlers",
            "is_active": True,
        }
    ]).to_csv(data_dir / "synthetic_products.csv", index=False)
    pd.DataFrame([
        {
            "preset_id": "baby_bath",
            "label": "Baby bath gifts",
            "query_text": "cute duck gifts for baby bath time",
            "default_threshold": 0.22,
        }
    ]).to_csv(data_dir / "search_examples.csv", index=False)
    con = duckdb.connect()
    con.execute(
        """
        CREATE TABLE products AS
        SELECT
          'DW1'::VARCHAR AS product_id,
          'Toy'::VARCHAR AS product_family,
          true AS is_active,
          'Duck bath toy for toddlers'::VARCHAR AS search_text;
        """
    )
    con.execute(
        """
        CREATE TABLE sales_line_items AS
        SELECT
          'ORD1'::VARCHAR AS order_id,
          DATE '2025-01-01' AS order_date,
          'DW1'::VARCHAR AS product_id,
          2::INTEGER AS quantity,
          20.0::DOUBLE AS revenue,
          8.0::DOUBLE AS margin,
          'West'::VARCHAR AS region,
          'web'::VARCHAR AS channel;
        """
    )

    load_to_motherduck.create_toy_embedding_tables(con, data_dir, dimensions=8)
    load_to_motherduck.create_local_marts_and_projection(con, dimensions=8)

    overview = con.execute("SELECT products, active_products, product_families, sales_line_items FROM duckworth_overview").fetchone()
    assert overview == (1, 1, 1, 1)
    method = con.execute("SELECT projection_method FROM product_semantic_projection").fetchone()[0]
    assert method == "umap"


def test_persist_umap_projection_centers_real_embedding_coordinates():
    con = duckdb.connect()
    con.execute(
        """
        CREATE TABLE product_embeddings AS
        SELECT *
        FROM (
          VALUES
            ('DW01', [1.0, 0.0, 0.0, 0.0]::DOUBLE[4]),
            ('DW02', [0.9, 0.1, 0.0, 0.0]::DOUBLE[4]),
            ('DW03', [0.8, 0.2, 0.0, 0.0]::DOUBLE[4]),
            ('DW04', [0.0, 1.0, 0.0, 0.0]::DOUBLE[4]),
            ('DW05', [0.0, 0.9, 0.1, 0.0]::DOUBLE[4]),
            ('DW06', [0.0, 0.8, 0.2, 0.0]::DOUBLE[4]),
            ('DW07', [0.0, 0.0, 1.0, 0.0]::DOUBLE[4]),
            ('DW08', [0.0, 0.0, 0.9, 0.1]::DOUBLE[4])
        ) AS t(product_id, product_embedding);
        """
    )

    load_to_motherduck.persist_umap_projection(con)

    rows = con.execute(
        """
        SELECT
          COUNT(*) AS n,
          AVG(x_semantic) AS avg_x,
          AVG(y_semantic) AS avg_y,
          MIN(x_semantic) AS min_x,
          MAX(x_semantic) AS max_x,
          MIN(y_semantic) AS min_y,
          MAX(y_semantic) AS max_y,
          MIN(projection_method) AS method,
          MIN(projection_component_1_variance) AS pc1_variance,
          MIN(projection_metric) AS metric,
          MIN(projection_n_neighbors) AS n_neighbors,
          MIN(projection_min_dist) AS min_dist,
          MIN(projection_spread) AS spread
        FROM product_semantic_projection;
        """
    ).fetchone()

    assert rows[0] == 8
    assert abs(rows[1]) < 1e-5
    assert abs(rows[2]) < 1e-5
    assert rows[3] < rows[4]
    assert rows[5] < rows[6]
    assert rows[7] == "umap"
    assert rows[8] is None
    assert rows[9] == "l2_normalized_umap_cosine"
    assert rows[10] == min(load_to_motherduck.UMAP_N_NEIGHBORS, 7)
    assert rows[11] == load_to_motherduck.UMAP_MIN_DIST
    assert rows[12] == load_to_motherduck.UMAP_SPREAD


def test_umap_projection_l2_normalizes_before_layout():
    import numpy as np

    vectors = np.asarray([[1.0, 0.0], [10.0, 0.0], [0.0, 2.0]], dtype=float)

    unit_vectors = load_to_motherduck._l2_normalize_matrix(vectors)

    assert np.allclose(unit_vectors[0], unit_vectors[1])
    assert np.allclose(unit_vectors[2], [0.0, 1.0])


def test_toy_embedding_pipeline_supports_raw_similarity_queries():
    con = duckdb.connect()
    load_to_motherduck.load_csv_tables(con, DATA)
    load_to_motherduck.create_toy_embedding_pipeline(con, DATA, SQL, "memory")

    selected_products = con.execute(
        """
        SELECT selected_products
        FROM memory.main.semantic_shelf_kpis(
          'baby_bath',
          'cute duck gifts for baby bath time',
          0.20,
          DATE '2025-01-01',
          DATE '2026-05-01',
          'all',
          'all'
        );
        """
    ).fetchone()[0]
    assert selected_products > 0


def test_existing_embedding_mode_reuses_persisted_vectors_without_embedding_sql(monkeypatch):
    con = PipelineConnection()
    executed_files = []
    called = []

    def fake_execute_sql_file(con, path, database):
        executed_files.append(path.name)

    monkeypatch.setattr(load_to_motherduck, "execute_sql_file", fake_execute_sql_file)
    monkeypatch.setattr(load_to_motherduck, "validate_existing_embedding_contract", lambda con, database: called.append("validate"))
    monkeypatch.setattr(load_to_motherduck, "persist_umap_projection", lambda con: called.append("umap"))
    monkeypatch.setattr(load_to_motherduck, "create_catalog_views", lambda con: called.append("views"))

    load_to_motherduck.create_embedding_pipeline(
        con,
        DATA,
        SQL,
        "duckworth",
        embedding_mode="existing",
    )

    assert "02_create_embeddings.sql" not in executed_files
    assert executed_files == ["03_create_marts.sql", "04_create_macros.sql"]
    assert called == ["validate", "umap", "views"]
    assert any("UPDATE preset_query_embeddings" in sql for sql, _ in con.calls)


def test_existing_embedding_contract_rejects_sparse_toy_vectors():
    con = duckdb.connect()
    con.execute(
        """
        CREATE TABLE products AS
        SELECT 'DW1'::VARCHAR AS product_id, true AS is_active
        UNION ALL
        SELECT 'DW2'::VARCHAR AS product_id, true AS is_active;
        """
    )
    con.execute("CREATE TABLE search_examples AS SELECT 'baby_bath'::VARCHAR AS preset_id;")
    con.execute(
        """
        CREATE TABLE product_embeddings AS
        SELECT 'DW1'::VARCHAR AS product_id, [1.0, 0.0, 0.0, 0.0]::DOUBLE[4] AS product_embedding
        UNION ALL
        SELECT 'DW2'::VARCHAR AS product_id, [0.0, 1.0, 0.0, 0.0]::DOUBLE[4] AS product_embedding;
        """
    )
    con.execute(
        """
        CREATE TABLE preset_query_embeddings AS
        SELECT 'baby_bath'::VARCHAR AS preset_id, [1.0, 0.0, 0.0, 0.0]::DOUBLE[4] AS query_embedding;
        """
    )

    try:
        load_to_motherduck.validate_existing_embedding_contract(con, "memory")
    except SystemExit as exc:
        assert "sparse/toy-local" in str(exc)
    else:
        raise AssertionError("sparse toy vectors should not be accepted as existing live embeddings")


def test_existing_embedding_contract_accepts_dense_vectors():
    con = duckdb.connect()
    con.execute(
        """
        CREATE TABLE products AS
        SELECT 'DW1'::VARCHAR AS product_id, true AS is_active
        UNION ALL
        SELECT 'DW2'::VARCHAR AS product_id, true AS is_active;
        """
    )
    con.execute("CREATE TABLE search_examples AS SELECT 'baby_bath'::VARCHAR AS preset_id;")
    con.execute(
        """
        CREATE TABLE product_embeddings AS
        SELECT 'DW1'::VARCHAR AS product_id, [0.1, 0.2, 0.3, 0.4]::DOUBLE[4] AS product_embedding
        UNION ALL
        SELECT 'DW2'::VARCHAR AS product_id, [0.2, 0.3, 0.4, 0.5]::DOUBLE[4] AS product_embedding;
        """
    )
    con.execute(
        """
        CREATE TABLE preset_query_embeddings AS
        SELECT 'baby_bath'::VARCHAR AS preset_id, [0.4, 0.3, 0.2, 0.1]::DOUBLE[4] AS query_embedding;
        """
    )

    load_to_motherduck.validate_existing_embedding_contract(con, "memory")


def test_existing_embedding_mode_requires_raw_similarity_sql():
    source = MODULE_PATH.read_text(encoding="utf-8")
    macros = (SQL / "04_create_macros.sql").read_text(encoding="utf-8")

    assert "array_cosine_similarity(e.product_embedding, q.query_embedding)::DOUBLE AS similarity" in source
    assert "array_cosine_similarity(e.product_embedding, q.query_embedding)::DOUBLE AS similarity" in macros
    for forbidden in ["* 2.4", "+ 0.15", "GREATEST(0.0, array_cosine_similarity", "LEAST(", "LIKE '%peking%'", "LIKE '%kitchen%'"]:
        assert forbidden not in source
        assert forbidden not in macros


def test_toy_embedding_mode_is_blocked_for_live_dive_creation():
    con = PipelineConnection()

    try:
        load_to_motherduck.ensure_embedding_mode_can_create_dive("toy-local", allow_toy_embeddings=False)
    except SystemExit as exc:
        assert "--allow-toy-embeddings" in str(exc)
    else:
        raise AssertionError("toy-local mode should require explicit opt-in before creating a Dive")

    load_to_motherduck.ensure_embedding_mode_can_create_dive("toy-local", allow_toy_embeddings=True)
