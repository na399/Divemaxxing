-- DuckWorth reusable semantic-search macros.
-- These are table macros so Dives can stay readable.

CREATE OR REPLACE MACRO resolved_query_embedding(p_preset_id, p_query_text) AS TABLE (
  SELECT
    query_embedding,
    label AS query_label,
    query_text AS effective_query_text,
    default_threshold
  FROM duckworth.main.preset_query_embeddings
  WHERE p_preset_id IS NOT NULL
    AND preset_id = p_preset_id

  UNION ALL

  SELECT
    embedding(p_query_text) AS query_embedding,
    'Custom search' AS query_label,
    p_query_text AS effective_query_text,
    0.56::DOUBLE AS default_threshold
  WHERE p_preset_id IS NULL
     OR NOT EXISTS (
       SELECT 1
       FROM duckworth.main.preset_query_embeddings
       WHERE preset_id = p_preset_id
     )
  LIMIT 1
);

CREATE OR REPLACE MACRO semantic_product_scores(p_preset_id, p_query_text) AS TABLE (
  WITH q AS (
    SELECT query_embedding, query_label, effective_query_text, default_threshold
    FROM duckworth.main.resolved_query_embedding(p_preset_id, p_query_text)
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
  FROM duckworth.main.product_embeddings e
  JOIN duckworth.main.products p USING (product_id)
  LEFT JOIN duckworth.main.product_semantic_projection proj USING (product_id)
  CROSS JOIN q
  WHERE e.product_embedding IS NOT NULL
);

CREATE OR REPLACE MACRO semantic_product_search(
  p_preset_id,
  p_query_text,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH scores AS (
    SELECT *
    FROM duckworth.main.semantic_product_scores(p_preset_id, p_query_text)
  ),
  sales AS (
    SELECT
      product_id,
      SUM(units)::INTEGER AS units,
      SUM(revenue)::DOUBLE AS revenue,
      SUM(margin)::DOUBLE AS margin,
      SUM(orders)::INTEGER AS orders
    FROM duckworth.main.monthly_product_sales
    WHERE month BETWEEN date_trunc('month', p_start_month)::DATE AND date_trunc('month', p_end_month)::DATE
      AND (p_region = 'all' OR region = p_region)
      AND (p_channel = 'all' OR channel = p_channel)
    GROUP BY product_id
  )
  SELECT
    sc.product_id,
    sc.sku,
    sc.product_name,
    sc.product_category,
    sc.product_family,
    sc.brand,
    sc.price,
    sc.product_description,
    sc.search_text,
    sc.seasonality_profile,
    sc.x_semantic,
    sc.y_semantic,
    sc.query_label,
    sc.effective_query_text,
    sc.default_threshold,
    sc.similarity,
    COALESCE(sa.units, 0)::INTEGER AS units,
    COALESCE(sa.revenue, 0)::DOUBLE AS revenue,
    COALESCE(sa.margin, 0)::DOUBLE AS margin,
    CASE WHEN COALESCE(sa.revenue, 0) = 0 THEN NULL ELSE COALESCE(sa.margin, 0) / NULLIF(sa.revenue, 0) END AS margin_rate,
    COALESCE(sa.orders, 0)::INTEGER AS orders,
    CASE
      WHEN sc.similarity >= p_threshold THEN 'included'
      WHEN sc.similarity >= p_threshold - 0.03 THEN 'borderline'
      WHEN sc.similarity >= p_threshold - 0.08 THEN 'nearby'
      ELSE 'outside'
    END AS shelf_status
  FROM scores sc
  LEFT JOIN sales sa USING (product_id)
  WHERE sc.similarity >= p_threshold - 0.08
  ORDER BY
    CASE shelf_status WHEN 'included' THEN 0 WHEN 'borderline' THEN 1 WHEN 'nearby' THEN 2 ELSE 3 END,
    sc.similarity DESC,
    revenue DESC
  LIMIT 500
);

CREATE OR REPLACE MACRO semantic_shelf_kpis(
  p_preset_id,
  p_query_text,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH selected AS (
    SELECT *
    FROM duckworth.main.semantic_product_search(p_preset_id, p_query_text, p_threshold, p_start_month, p_end_month, p_region, p_channel)
    WHERE similarity >= p_threshold
  )
  SELECT
    COUNT(*)::INTEGER AS selected_products,
    COALESCE(SUM(units), 0)::INTEGER AS units,
    COALESCE(SUM(revenue), 0)::DOUBLE AS revenue,
    COALESCE(SUM(margin), 0)::DOUBLE AS margin,
    COALESCE(SUM(margin) / NULLIF(SUM(revenue), 0), 0)::DOUBLE AS margin_rate,
    COALESCE(AVG(similarity), 0)::DOUBLE AS avg_similarity,
    COALESCE(COUNT(DISTINCT product_family), 0)::INTEGER AS family_count,
    COALESCE(MAX(revenue), 0)::DOUBLE AS top_product_revenue
  FROM selected
);

CREATE OR REPLACE MACRO semantic_shelf_trend(
  p_preset_id,
  p_query_text,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH selected AS (
    SELECT product_id, similarity
    FROM duckworth.main.semantic_product_scores(p_preset_id, p_query_text)
    WHERE similarity >= p_threshold
  )
  SELECT
    m.month,
    COALESCE(SUM(m.units), 0)::INTEGER AS units,
    COALESCE(SUM(m.revenue), 0)::DOUBLE AS revenue,
    COALESCE(SUM(m.margin), 0)::DOUBLE AS margin,
    COALESCE(SUM(m.margin) / NULLIF(SUM(m.revenue), 0), 0)::DOUBLE AS margin_rate
  FROM duckworth.main.monthly_product_sales m
  JOIN selected s USING (product_id)
  WHERE m.month BETWEEN date_trunc('month', p_start_month)::DATE AND date_trunc('month', p_end_month)::DATE
    AND (p_region = 'all' OR m.region = p_region)
    AND (p_channel = 'all' OR m.channel = p_channel)
  GROUP BY m.month
  ORDER BY m.month
);

CREATE OR REPLACE MACRO semantic_family_mix(
  p_preset_id,
  p_query_text,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH selected AS (
    SELECT *
    FROM duckworth.main.semantic_product_search(p_preset_id, p_query_text, p_threshold, p_start_month, p_end_month, p_region, p_channel)
    WHERE similarity >= p_threshold
  )
  SELECT
    product_family,
    COUNT(*)::INTEGER AS products,
    SUM(units)::INTEGER AS units,
    SUM(revenue)::DOUBLE AS revenue,
    SUM(margin)::DOUBLE AS margin,
    SUM(margin) / NULLIF(SUM(revenue), 0) AS margin_rate,
    AVG(similarity)::DOUBLE AS avg_similarity
  FROM selected
  GROUP BY product_family
  ORDER BY revenue DESC NULLS LAST, products DESC
);

CREATE OR REPLACE MACRO threshold_sensitivity(
  p_preset_id,
  p_query_text,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH threshold_values AS (
    SELECT range::DOUBLE / 100.0 AS threshold
    FROM range(32, 79, 4)
  ),
  scores AS (
    SELECT *
    FROM duckworth.main.semantic_product_scores(p_preset_id, p_query_text)
  ),
  sales AS (
    SELECT
      product_id,
      SUM(units)::INTEGER AS units,
      SUM(revenue)::DOUBLE AS revenue,
      SUM(margin)::DOUBLE AS margin
    FROM duckworth.main.monthly_product_sales
    WHERE month BETWEEN date_trunc('month', p_start_month)::DATE AND date_trunc('month', p_end_month)::DATE
      AND (p_region = 'all' OR region = p_region)
      AND (p_channel = 'all' OR channel = p_channel)
    GROUP BY product_id
  ),
  score_sales AS (
    SELECT
      s.product_id,
      s.similarity,
      COALESCE(sa.units, 0) AS units,
      COALESCE(sa.revenue, 0) AS revenue,
      COALESCE(sa.margin, 0) AS margin
    FROM scores s
    LEFT JOIN sales sa USING (product_id)
  )
  SELECT
    tv.threshold,
    COUNT(*) FILTER (WHERE ss.similarity >= tv.threshold)::INTEGER AS product_count,
    COALESCE(SUM(ss.units) FILTER (WHERE ss.similarity >= tv.threshold), 0)::INTEGER AS units,
    COALESCE(SUM(ss.revenue) FILTER (WHERE ss.similarity >= tv.threshold), 0)::DOUBLE AS revenue,
    COALESCE(SUM(ss.margin) FILTER (WHERE ss.similarity >= tv.threshold), 0)::DOUBLE AS margin,
    COALESCE(AVG(ss.similarity) FILTER (WHERE ss.similarity >= tv.threshold), 0)::DOUBLE AS avg_similarity
  FROM threshold_values tv
  CROSS JOIN score_sales ss
  GROUP BY tv.threshold
  ORDER BY tv.threshold
);

CREATE OR REPLACE MACRO keyword_vs_semantic(
  p_preset_id,
  p_query_text,
  p_keyword,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel
) AS TABLE (
  WITH semantic_selected AS (
    SELECT product_id
    FROM duckworth.main.semantic_product_scores(p_preset_id, p_query_text)
    WHERE similarity >= p_threshold
  ),
  keyword_selected AS (
    SELECT product_id
    FROM duckworth.main.products
    WHERE lower(search_text) LIKE '%' || lower(p_keyword) || '%'
      AND is_active = true
  ),
  sales AS (
    SELECT
      product_id,
      SUM(units)::INTEGER AS units,
      SUM(revenue)::DOUBLE AS revenue,
      SUM(margin)::DOUBLE AS margin
    FROM duckworth.main.monthly_product_sales
    WHERE month BETWEEN date_trunc('month', p_start_month)::DATE AND date_trunc('month', p_end_month)::DATE
      AND (p_region = 'all' OR region = p_region)
      AND (p_channel = 'all' OR channel = p_channel)
    GROUP BY product_id
  ),
  semantic_metrics AS (
    SELECT
      'semantic' AS method,
      COUNT(*)::INTEGER AS products,
      COALESCE(SUM(s.units), 0)::INTEGER AS units,
      COALESCE(SUM(s.revenue), 0)::DOUBLE AS revenue,
      COALESCE(SUM(s.margin), 0)::DOUBLE AS margin
    FROM semantic_selected x
    LEFT JOIN sales s USING (product_id)
  ),
  keyword_metrics AS (
    SELECT
      'keyword' AS method,
      COUNT(*)::INTEGER AS products,
      COALESCE(SUM(s.units), 0)::INTEGER AS units,
      COALESCE(SUM(s.revenue), 0)::DOUBLE AS revenue,
      COALESCE(SUM(s.margin), 0)::DOUBLE AS margin
    FROM keyword_selected x
    LEFT JOIN sales s USING (product_id)
  )
  SELECT * FROM semantic_metrics
  UNION ALL
  SELECT * FROM keyword_metrics
);

CREATE OR REPLACE MACRO semantic_top_products_by_revenue(
  p_preset_id,
  p_query_text,
  p_threshold,
  p_start_month,
  p_end_month,
  p_region,
  p_channel,
  p_limit
) AS TABLE (
  SELECT *
  FROM duckworth.main.semantic_product_search(p_preset_id, p_query_text, p_threshold, p_start_month, p_end_month, p_region, p_channel)
  WHERE similarity >= p_threshold
  ORDER BY revenue DESC, similarity DESC
  LIMIT p_limit
);
