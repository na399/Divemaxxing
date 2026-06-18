-- DuckWorth sales and visualization marts.
-- Assumes products, sales_line_items, product_embeddings, and preset_query_embeddings already exist.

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

-- Placeholder projection. The Python loader overwrites this with UMAP coordinates
-- computed from product_embeddings and persists the result back to MotherDuck.
CREATE OR REPLACE TABLE product_semantic_projection AS
SELECT
  e.product_id,
  0.0::DOUBLE AS x_semantic,
  0.0::DOUBLE AS y_semantic,
  'pending_umap'::VARCHAR AS projection_method,
  NULL::DOUBLE AS projection_component_1_variance,
  NULL::DOUBLE AS projection_component_2_variance,
  NULL::INTEGER AS projection_n_neighbors,
  NULL::DOUBLE AS projection_min_dist,
  NULL::DOUBLE AS projection_spread,
  'umap_pending'::VARCHAR AS projection_metric
FROM product_embeddings e;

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
