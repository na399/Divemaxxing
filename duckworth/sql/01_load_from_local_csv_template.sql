-- Template for manual CSV loading.
-- Replace /ABS/PATH/duckworth with the absolute path to the project root on your machine.
-- The Python loader does this automatically and is the recommended path.

USE duckworth;

CREATE OR REPLACE TABLE products AS
SELECT * FROM read_csv_auto('/ABS/PATH/duckworth/data/synthetic_products.csv', header = true, sample_size = -1);

CREATE OR REPLACE TABLE sales_line_items AS
SELECT * FROM read_csv_auto('/ABS/PATH/duckworth/data/synthetic_sales_line_items.csv', header = true, sample_size = -1);

CREATE OR REPLACE TABLE search_examples AS
SELECT * FROM read_csv_auto('/ABS/PATH/duckworth/data/search_examples.csv', header = true, sample_size = -1);

CREATE OR REPLACE TABLE data_dictionary AS
SELECT * FROM read_csv_auto('/ABS/PATH/duckworth/data/data_dictionary.csv', header = true, sample_size = -1);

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

CREATE OR REPLACE TABLE search_examples AS
SELECT
  preset_id::VARCHAR AS preset_id,
  label::VARCHAR AS label,
  query_text::VARCHAR AS query_text,
  default_threshold::DOUBLE AS default_threshold
FROM search_examples;
