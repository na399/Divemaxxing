#!/usr/bin/env python3
"""Load seed tables into MotherDuck via the DuckDB Python package.

Usage:
  export MOTHERDUCK_TOKEN=...
  uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck

The script connects to md:<database> and runs schema + seed + views.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import time
from pathlib import Path
from typing import Any


CC_LICENSES = {
    'http://creativecommons.org/publicdomain/zero/1.0/': 'CC0_1_0',
    'https://creativecommons.org/publicdomain/zero/1.0/': 'CC0_1_0',
    'http://creativecommons.org/licenses/by/4.0/': 'CC_BY_4_0',
    'https://creativecommons.org/licenses/by/4.0/': 'CC_BY_4_0',
    'http://creativecommons.org/licenses/by-nc/4.0/': 'CC_BY_NC_4_0',
    'https://creativecommons.org/licenses/by-nc/4.0/': 'CC_BY_NC_4_0',
}


def sql_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def sql_string_list(values: list[str]) -> str:
    return '[' + ', '.join(sql_literal(value) for value in values) + ']'


def qualify_sql(sql: str, safe_database: str) -> str:
    sql = sql.replace(
        'CREATE SCHEMA IF NOT EXISTS what_the_duck;',
        f'CREATE SCHEMA IF NOT EXISTS {safe_database}.what_the_duck;',
    )
    return sql.replace('what_the_duck.', f'{safe_database}.what_the_duck.')


def embedding_values(value: Any) -> list[float]:
    if hasattr(value, 'values'):
        value = value.values
    return [float(item) for item in value]


def is_embedding_tier_error(exc: BaseException) -> bool:
    text = str(exc).lower()
    return 'paid tier' in text and 'embedding' in text


def normalize_cc_license(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if text in CC_LICENSES:
        return CC_LICENSES[text]
    lower = text.lower().rstrip('/')
    if lower.endswith('/publicdomain/zero/1.0'):
        return 'CC0_1_0'
    if lower.endswith('/licenses/by/4.0'):
        return 'CC_BY_4_0'
    if lower.endswith('/licenses/by-nc/4.0'):
        return 'CC_BY_NC_4_0'
    if text in {'CC0_1_0', 'CC_BY_4_0', 'CC_BY_NC_4_0'}:
        return text
    return None


def thumbnail_url(identifier: Any) -> str | None:
    if identifier is None:
        return None
    url = str(identifier).strip()
    if not url.lower().startswith(('http://', 'https://')):
        return None
    if url.startswith('http://'):
        url = 'https://' + url[len('http://'):]
    url = url.replace('/original.', '/small.')
    url = url.replace('/medium.', '/small.')
    url = re.sub(r'_(b|c|h|k|o)\.(jpe?g)(\?.*)?$', r'_n.\2\3', url, flags=re.IGNORECASE)
    if not re.search(r'\.(jpe?g)(\?.*)?$', url, re.IGNORECASE):
        return None
    return url


def hydrate_release_taxon_keys_from_manifest(con, safe_database: str, root: Path) -> None:
    try:
        import pandas as pd
    except Exception as exc:  # pragma: no cover
        raise SystemExit('Hydrating GBIF taxon keys requires pandas from requirements.txt.') from exc

    manifest_path = root / 'data' / 'gbif' / 'occurrence_manifest.json'
    if not manifest_path.exists():
        return
    records = json.loads(manifest_path.read_text(encoding='utf-8'))
    rows = [
        {
            'version': item.get('version'),
            'scientific_name': item.get('scientific_name'),
            'gbif_taxon_key': item.get('gbif_taxon_key'),
        }
        for item in records
        if item.get('scientific_name') and item.get('gbif_taxon_key')
    ]
    if not rows:
        return
    schema = f'{safe_database}.what_the_duck'
    con.register('wtd_manifest_taxon_keys_df', pd.DataFrame(rows))
    try:
        con.execute("""
            CREATE OR REPLACE TEMP TABLE wtd_manifest_taxon_keys AS
            SELECT
              version::VARCHAR AS version,
              scientific_name::VARCHAR AS scientific_name,
              gbif_taxon_key::BIGINT AS gbif_taxon_key
            FROM wtd_manifest_taxon_keys_df;
        """)
        con.execute(f"""
            UPDATE {schema}.duckdb_releases AS r
            SET gbif_taxon_key = COALESCE(r.gbif_taxon_key, m.gbif_taxon_key)
            FROM wtd_manifest_taxon_keys AS m
            WHERE r.version = m.version
              AND r.scientific_name = m.scientific_name
              AND m.gbif_taxon_key IS NOT NULL;
        """)
    finally:
        con.unregister('wtd_manifest_taxon_keys_df')
    print(f'Hydrated GBIF taxon keys from {manifest_path.name}: {len(rows)} candidate releases.')


def read_featured_photo_sources(root: Path) -> dict[str, set[str]]:
    path = root / 'data' / 'seed' / 'featured_photo_sources.csv'
    if not path.exists():
        return {}
    with path.open(newline='', encoding='utf-8') as handle:
        rows = csv.DictReader(handle)
        featured: dict[str, set[str]] = {}
        for row in rows:
            scientific_name = (row.get('scientific_name') or '').strip()
            source_url = thumbnail_url(row.get('source_url'))
            if scientific_name and source_url:
                featured.setdefault(scientific_name, set()).add(source_url)
        return featured


def persist_basemap_geojson(con, safe_database: str, root: Path) -> None:
    try:
        import pandas as pd
    except Exception as exc:  # pragma: no cover
        raise SystemExit('Persisting basemap GeoJSON requires pandas from requirements.txt.') from exc

    basemap_path = root / 'data' / 'basemaps' / 'ne_110m_land.geojson'
    if not basemap_path.exists():
        raise SystemExit(f'Missing basemap GeoJSON: {basemap_path}')

    schema = f'{safe_database}.what_the_duck'
    basemap_df = pd.DataFrame([{
        'name': 'ne_110m_land',
        'source': 'Natural Earth 1:110m land, public domain',
        'geojson': basemap_path.read_text(encoding='utf-8'),
    }])
    con.register('wtd_basemap_geojson_df', basemap_df)
    try:
        con.execute(f"""
            CREATE OR REPLACE TABLE {schema}.basemap_geojson AS
            SELECT
              name::VARCHAR AS name,
              source::VARCHAR AS source,
              geojson::VARCHAR AS geojson,
              current_timestamp AS loaded_at
            FROM wtd_basemap_geojson_df;
        """)
    finally:
        con.unregister('wtd_basemap_geojson_df')
    print(f'Persisted basemap GeoJSON: {basemap_path.name} ({basemap_path.stat().st_size:,} bytes).')


def persist_photo_thumbnails(
    con,
    safe_database: str,
    root: Path,
    per_species: int = 4,
    sleep_seconds: float = 1.2,
    species_limit: int | None = None,
    versions: set[str] | None = None,
) -> None:
    try:
        import pandas as pd
    except Exception as exc:  # pragma: no cover
        raise SystemExit('Persisting GBIF photo thumbnails requires pandas from requirements.txt.') from exc

    hydrate_release_taxon_keys_from_manifest(con, safe_database, root)
    schema = f'{safe_database}.what_the_duck'
    species_sql = f"""
        SELECT version, scientific_name, common_name, codename, gbif_taxon_key
        FROM {schema}.duckdb_releases
        WHERE gbif_taxon_key IS NOT NULL
          AND COALESCE(is_fictional, false) = false
          AND COALESCE(is_extinct, false) = false
        ORDER BY release_date DESC
    """
    species_rows = con.execute(species_sql).fetchall()
    if versions:
        species_rows = [row for row in species_rows if str(row[0]) in versions]
    if species_limit is not None:
        species_rows = species_rows[:species_limit]
    if not species_rows:
        raise SystemExit('No living releases with GBIF taxon keys found. Run the main load first.')

    photo_rows: list[dict[str, str]] = []
    featured_sources = read_featured_photo_sources(root)
    for idx, (_version, scientific_name, common_name, codename, taxon_key) in enumerate(species_rows, start=1):
        url = (
            'https://api.gbif.org/v1/occurrence/search'
            f'?taxonKey={int(taxon_key)}'
            '&mediaType=StillImage'
            '&license=CC0_1_0&license=CC_BY_4_0&license=CC_BY_NC_4_0'
            '&limit=40'
        )
        rows = con.execute(
            """
            WITH payload AS (
              SELECT unnest(results) AS occ
              FROM read_json(?)
            ),
            media_rows AS (
              SELECT unnest(occ.media) AS media
              FROM payload
              WHERE occ.media IS NOT NULL
                AND len(occ.media) > 0
            )
            SELECT
              media.identifier::VARCHAR AS identifier,
              media.license::VARCHAR AS license,
              COALESCE(NULLIF(media.creator::VARCHAR, ''), 'Unknown') AS creator,
              media.format::VARCHAR AS format
            FROM media_rows
            LIMIT 40;
            """,
            [url],
        ).fetchall()
        candidates: list[dict[str, str]] = []
        seen_urls: set[str] = set()
        preferred_sources = featured_sources.get(str(scientific_name), set())
        for identifier, license_value, creator, media_format in rows:
            license_name = normalize_cc_license(license_value)
            thumb = thumbnail_url(identifier)
            if not license_name or not thumb or thumb in seen_urls:
                continue
            if media_format and not str(media_format).lower().startswith('image/'):
                continue
            is_preferred = thumb in preferred_sources
            if len(candidates) >= per_species and not is_preferred:
                continue
            seen_urls.add(thumb)
            candidates.append({
                'scientific_name': str(scientific_name),
                'source_url': thumb,
                'creator': str(creator or 'Unknown'),
                'license': license_name,
            })
        candidates.sort(key=lambda item: (item['source_url'] not in preferred_sources, item['source_url']))

        fetched = fetch_photo_data_urls(con, candidates)
        photo_rows.extend(fetched)
        print(f'GBIF photos: {codename} / {common_name}: {len(fetched)} thumbnail(s).')
        if idx < len(species_rows) and sleep_seconds > 0:
            time.sleep(sleep_seconds)

    if not photo_rows:
        raise SystemExit('No GBIF photo thumbnails fetched; keeping any existing photo_thumbs table unchanged.')

    con.register('wtd_photo_thumbs_df', pd.DataFrame(photo_rows))
    try:
        if versions:
            con.execute(f"""
                DELETE FROM {schema}.photo_thumbs
                WHERE scientific_name IN (
                  SELECT DISTINCT scientific_name::VARCHAR
                  FROM wtd_photo_thumbs_df
                );
            """)
            con.execute(f"""
                INSERT INTO {schema}.photo_thumbs
                SELECT
                  scientific_name::VARCHAR AS scientific_name,
                  data_url::VARCHAR AS data_url,
                  creator::VARCHAR AS creator,
                  license::VARCHAR AS license,
                  source_url::VARCHAR AS source_url,
                  current_timestamp AS loaded_at
                FROM wtd_photo_thumbs_df;
            """)
        else:
            con.execute(f"""
                CREATE OR REPLACE TABLE {schema}.photo_thumbs AS
                SELECT
                  scientific_name::VARCHAR AS scientific_name,
                  data_url::VARCHAR AS data_url,
                  creator::VARCHAR AS creator,
                  license::VARCHAR AS license,
                  source_url::VARCHAR AS source_url,
                  current_timestamp AS loaded_at
                FROM wtd_photo_thumbs_df;
            """)
    finally:
        con.unregister('wtd_photo_thumbs_df')
    print(f'Persisted GBIF photo thumbnails: {len(photo_rows)} rows across {len(species_rows)} species.')


def fetch_photo_data_urls(con, candidates: list[dict[str, str]]) -> list[dict[str, str]]:
    if not candidates:
        return []
    url_meta = {candidate['source_url']: candidate for candidate in candidates}
    urls = [candidate['source_url'] for candidate in candidates]
    try:
        rows = con.execute(f"""
            SELECT
              filename::VARCHAR AS source_url,
              'data:image/jpeg;base64,' || to_base64(content) AS data_url
            FROM read_blob({sql_string_list(urls)});
        """).fetchall()
    except BaseException as exc:
        print(f'GBIF photos: batch read_blob failed ({str(exc)[:160]}). Retrying individually.')
        rows = []
        for url in urls:
            try:
                rows.extend(con.execute(f"""
                    SELECT
                      filename::VARCHAR AS source_url,
                      'data:image/jpeg;base64,' || to_base64(content) AS data_url
                    FROM read_blob({sql_string_list([url])});
                """).fetchall())
            except BaseException as item_exc:
                print(f'GBIF photos: skipped thumbnail {url} ({str(item_exc)[:120]}).')

    output = []
    for source_url, data_url in rows:
        meta = url_meta.get(str(source_url))
        if not meta:
            continue
        output.append({
            'scientific_name': meta['scientific_name'],
            'data_url': str(data_url),
            'creator': meta['creator'],
            'license': meta['license'],
            'source_url': meta['source_url'],
        })
    return output


def persist_motherduck_embeddings(con, safe_database: str, dimensions: int = 512) -> None:
    try:
        import pandas as pd
    except Exception as exc:  # pragma: no cover
        raise SystemExit('Persisting embeddings requires pandas from requirements.txt.') from exc

    schema = f'{safe_database}.what_the_duck'
    try:
        stage_rows = con.execute(f"""
            SELECT version, stage_name, embedding(embedded_text) AS embedding
            FROM {schema}.release_embedding_stages
            ORDER BY version, stage_order;
        """).fetchall()
        entity_rows = con.execute(f"""
            SELECT entity_id, embedding(rich_context) AS embedding_rich
            FROM {schema}.semantic_entities
            ORDER BY entity_id;
        """).fetchall()
        preset_rows = con.execute(f"""
            SELECT preset_id, label, query_text, display_order, embedding(query_text) AS query_embedding
            FROM {schema}.semantic_query_presets
            ORDER BY display_order;
        """).fetchall()
    except BaseException as exc:
        if is_embedding_tier_error(exc):
            raise SystemExit(
                'MotherDuck embedding() is unavailable for this organization tier. '
                'Enable a tier with embedding() support, then rerun with --embedding-mode motherduck.'
            ) from None
        raise

    stage_df = pd.DataFrame([
        {'version': row[0], 'stage_name': row[1], 'embedding': embedding_values(row[2])}
        for row in stage_rows
    ])
    entity_df = pd.DataFrame([
        {'entity_id': row[0], 'embedding_rich': embedding_values(row[1])}
        for row in entity_rows
    ])
    preset_df = pd.DataFrame([
        {
            'preset_id': row[0],
            'label': row[1],
            'query_text': row[2],
            'display_order': row[3],
            'query_embedding': embedding_values(row[4]),
        }
        for row in preset_rows
    ])

    con.register('wtd_stage_embeddings_df', stage_df)
    con.register('wtd_entity_embeddings_df', entity_df)
    con.register('wtd_preset_embeddings_df', preset_df)
    try:
        con.execute(f"""
            CREATE OR REPLACE TEMP TABLE wtd_stage_embeddings AS
            SELECT
              version::VARCHAR AS version,
              stage_name::VARCHAR AS stage_name,
              embedding::FLOAT[{dimensions}] AS embedding
            FROM wtd_stage_embeddings_df;
        """)
        con.execute(f"""
            UPDATE {schema}.release_embedding_stages AS s
            SET embedding = e.embedding
            FROM wtd_stage_embeddings AS e
            WHERE s.version = e.version
              AND s.stage_name = e.stage_name;
        """)
        con.execute(f"""
            CREATE OR REPLACE TEMP TABLE wtd_entity_embeddings AS
            SELECT
              entity_id::VARCHAR AS entity_id,
              embedding_rich::FLOAT[{dimensions}] AS embedding_rich
            FROM wtd_entity_embeddings_df;
        """)
        con.execute(f"""
            UPDATE {schema}.semantic_entities AS s
            SET embedding_rich = e.embedding_rich
            FROM wtd_entity_embeddings AS e
            WHERE s.entity_id = e.entity_id;
        """)
        con.execute(f"""
            CREATE OR REPLACE TABLE {schema}.preset_query_embeddings AS
            SELECT
              preset_id::VARCHAR AS preset_id,
              label::VARCHAR AS label,
              query_text::VARCHAR AS query_text,
              display_order::INTEGER AS display_order,
              query_embedding::FLOAT[{dimensions}] AS query_embedding,
              current_timestamp AS embedded_at
            FROM wtd_preset_embeddings_df;
        """)
    finally:
        con.unregister('wtd_stage_embeddings_df')
        con.unregister('wtd_entity_embeddings_df')
        con.unregister('wtd_preset_embeddings_df')

    print(f'Persisted MotherDuck embeddings: {len(stage_rows)} release stages, {len(entity_rows)} semantic entities, {len(preset_rows)} presets.')


def persist_umap_projection(con, safe_database: str) -> None:
    try:
        import numpy as np
        import pandas as pd
        import umap  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise SystemExit('UMAP projection requires numpy, pandas, and umap-learn from requirements.txt.') from exc

    schema = f'{safe_database}.what_the_duck'
    stage_rows = con.execute(f"""
        SELECT
          'stage' AS kind,
          'stage:' || version || ':' || stage_name AS entity_id,
          version,
          stage_name,
          embedding
        FROM {schema}.release_embedding_stages
        WHERE embedding IS NOT NULL
        UNION ALL
        SELECT
          'entity' AS kind,
          entity_id,
          NULL AS version,
          NULL AS stage_name,
          embedding_rich AS embedding
        FROM {schema}.semantic_entities
        WHERE embedding_rich IS NOT NULL
        ORDER BY entity_id;
    """).fetchall()
    if not stage_rows:
        raise SystemExit('Cannot run UMAP projection: no persisted embeddings found.')

    vectors = np.asarray([embedding_values(row[4]) for row in stage_rows], dtype=float)
    if len(stage_rows) == 1 or np.allclose(vectors, vectors[0]):
        coords = np.zeros((len(stage_rows), 2), dtype=float)
        n_neighbors = 0
    else:
        n_neighbors = min(24, max(2, len(stage_rows) - 1))
        reducer = umap.UMAP(
            n_components=2,
            n_neighbors=n_neighbors,
            min_dist=0.28,
            spread=1.7,
            metric='cosine',
            random_state=42,
            init='random',
        )
        coords = np.asarray(reducer.fit_transform(vectors), dtype=float)
        if coords.shape[1] < 2:
            coords = np.column_stack([coords[:, 0], np.zeros(len(stage_rows))])
    coords = coords - coords.mean(axis=0, keepdims=True)
    max_abs = float(np.abs(coords).max()) or 1.0
    coords = coords / max_abs

    stage_payload = []
    entity_payload = []
    for row, xy in zip(stage_rows, coords):
        payload = {
            'entity_id': str(row[1]),
            'version': row[2],
            'stage_name': row[3],
            'x_umap': round(float(xy[0]), 6),
            'y_umap': round(float(xy[1]), 6),
        }
        if row[0] == 'stage':
            stage_payload.append(payload)
        else:
            entity_payload.append(payload)

    con.register('wtd_stage_projection_df', pd.DataFrame(stage_payload))
    con.register('wtd_entity_projection_df', pd.DataFrame(entity_payload))
    try:
        con.execute("""
            CREATE OR REPLACE TEMP TABLE wtd_stage_projection AS
            SELECT version::VARCHAR AS version, stage_name::VARCHAR AS stage_name, x_umap::DOUBLE AS x_umap, y_umap::DOUBLE AS y_umap
            FROM wtd_stage_projection_df;
        """)
        con.execute(f"""
            UPDATE {schema}.release_embedding_stages AS s
            SET x_umap = p.x_umap,
                y_umap = p.y_umap
            FROM wtd_stage_projection AS p
            WHERE s.version = p.version
              AND s.stage_name = p.stage_name;
        """)
        con.execute("""
            CREATE OR REPLACE TEMP TABLE wtd_entity_projection AS
            SELECT entity_id::VARCHAR AS entity_id, x_umap::DOUBLE AS x_umap, y_umap::DOUBLE AS y_umap
            FROM wtd_entity_projection_df;
        """)
        con.execute(f"""
            UPDATE {schema}.semantic_entities AS s
            SET x_umap = p.x_umap,
                y_umap = p.y_umap
            FROM wtd_entity_projection AS p
            WHERE s.entity_id = p.entity_id;
        """)
        con.execute(f"""
            CREATE OR REPLACE TABLE {schema}.semantic_projection_metadata AS
            SELECT
              'umap'::VARCHAR AS projection_method,
              'cosine'::VARCHAR AS projection_metric,
              {int(n_neighbors)}::INTEGER AS projection_n_neighbors,
              0.28::DOUBLE AS projection_min_dist,
              1.7::DOUBLE AS projection_spread,
              {len(stage_payload) + len(entity_payload)}::INTEGER AS projected_rows,
              current_timestamp AS projected_at;
        """)
    finally:
        con.unregister('wtd_stage_projection_df')
        con.unregister('wtd_entity_projection_df')
    print(f'Persisted UMAP projection coordinates for {len(stage_payload)} release stages and {len(entity_payload)} semantic entities.')


def smoke_checks(con, safe_database: str) -> None:
    schema = f'{safe_database}.what_the_duck'
    checks = {
        'releases': f'SELECT COUNT(*) FROM {schema}.duckdb_releases',
        'conservation statuses': f'SELECT COUNT(*) FROM {schema}.species_conservation_status',
        'species fun facts': f'SELECT COUNT(*) FROM {schema}.species_fun_facts',
        'semantic entities': f'SELECT COUNT(*) FROM {schema}.semantic_entities',
        'release embedding stages': f'SELECT COUNT(*) FROM {schema}.release_embedding_stages',
        'map points': f'SELECT COUNT(*) FROM {schema}.v_map_points',
        'basemap geojson': f'SELECT COUNT(*) FROM {schema}.basemap_geojson',
        'photo thumbnails': f'SELECT COUNT(*) FROM {schema}.photo_thumbs',
        'semantic map rows': f'SELECT COUNT(*) FROM {schema}.v_semantic_map',
        'semantic search rows': f'SELECT COUNT(*) FROM {schema}.v_semantic_search_index',
    }
    for label, sql in checks.items():
        value = con.execute(sql).fetchone()[0]
        print(f'Smoke: {label}: {value}')

    health_rows = con.execute(f"""
        SELECT table_name, rows_total, null_embeddings
        FROM {schema}.embedding_health
        ORDER BY table_name;
    """).fetchall()
    for table_name, rows_total, null_embeddings in health_rows:
        if int(rows_total) <= 0 or int(null_embeddings) != 0:
            raise SystemExit(f'Smoke failed: {table_name} rows={rows_total}, null_embeddings={null_embeddings}')
    print(f'Smoke: embedding health: {health_rows}')

    projection_rows = con.execute(f"""
        SELECT
          COUNT(*) AS rows_total,
          COUNT(*) FILTER (WHERE x_umap IS NULL OR y_umap IS NULL) AS null_projection_rows
        FROM (
          SELECT x_umap, y_umap FROM {schema}.release_embedding_stages
          UNION ALL
          SELECT x_umap, y_umap FROM {schema}.semantic_entities
        );
    """).fetchone()
    if int(projection_rows[0]) <= 0 or int(projection_rows[1]) != 0:
        raise SystemExit(f'Smoke failed: UMAP projection rows={projection_rows[0]}, null_projection_rows={projection_rows[1]}')

    metadata = con.execute(f"""
        SELECT projection_method, projection_metric, projection_n_neighbors, projection_min_dist, projection_spread, projected_rows
        FROM {schema}.semantic_projection_metadata
        LIMIT 1;
    """).fetchone()
    if not metadata:
        raise SystemExit('Smoke failed: semantic_projection_metadata is empty.')
    if str(metadata[0]) != 'umap':
        raise SystemExit(f'Smoke failed: semantic projection method is {metadata[0]}, expected umap.')
    if str(metadata[1]) != 'cosine':
        raise SystemExit(f'Smoke failed: UMAP projection metric is {metadata[1]}, expected cosine.')
    if int(metadata[2]) < 0:
        raise SystemExit(f'Smoke failed: UMAP n_neighbors is invalid: {metadata[2]}')
    if abs(float(metadata[3]) - 0.28) > 1e-9:
        raise SystemExit(f'Smoke failed: UMAP min_dist is {metadata[3]}, expected 0.28.')
    if abs(float(metadata[4]) - 1.7) > 1e-9:
        raise SystemExit(f'Smoke failed: UMAP spread is {metadata[4]}, expected 1.7.')
    if int(metadata[5]) != int(projection_rows[0]):
        raise SystemExit(f'Smoke failed: UMAP metadata rows={metadata[5]}, coordinate rows={projection_rows[0]}')
    print(f'Smoke: UMAP projection rows: {projection_rows[0]} metric={metadata[1]} n_neighbors={metadata[2]} spread={metadata[4]}')

    sample = con.execute(
        """
        SELECT entity_id, label
        FROM {schema}.v_semantic_search_index
        WHERE embedding_rich IS NOT NULL
        LIMIT 1
        """.format(schema=schema)
    ).fetchone()
    if sample:
        print(f'Smoke: semantic search has persisted embeddings: {sample[0]} ({sample[1]})')
    else:
        print('Smoke: semantic search embeddings are empty. Run with --run-embeddings when embedding() is available.')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', default='what_the_duck_db', help='MotherDuck database name')
    parser.add_argument('--data-dir', default='data/seed')
    parser.add_argument('--embedding-mode', choices=('motherduck', 'skip'), default='motherduck')
    parser.add_argument('--run-embeddings', action='store_true', help='Deprecated alias for --embedding-mode motherduck')
    parser.add_argument('--smoke-only', action='store_true', help='Skip loading and run read-only smoke checks')
    parser.add_argument('--basemap-only', action='store_true', help='Only create/update the basemap_geojson table')
    parser.add_argument('--photos-only', action='store_true', help='Only create/update GBIF photo_thumbs thumbnails')
    parser.add_argument('--load-photos', action='store_true', help='Also refresh GBIF photo_thumbs during the main load')
    parser.add_argument('--photo-limit-per-species', type=int, default=4, help='Maximum GBIF thumbnails to persist per living species')
    parser.add_argument('--photo-sleep', type=float, default=1.2, help='Seconds to sleep between GBIF species photo requests')
    parser.add_argument('--photo-species-limit', type=int, default=None, help='Optional cap on species fetched during photo refresh')
    parser.add_argument('--photo-versions', default='', help='Comma-separated release versions to refresh in photo_thumbs without replacing other species')
    args = parser.parse_args()

    token = os.getenv('MOTHERDUCK_TOKEN') or os.getenv('motherduck_token')
    if not token:
        raise SystemExit('Set MOTHERDUCK_TOKEN or motherduck_token first. Humanity survives by not hardcoding secrets.')

    try:
        import duckdb
    except ImportError as exc:
        raise SystemExit('Missing dependency. Run through: uv run --no-project --with-requirements requirements.txt ...') from exc

    root = Path(__file__).resolve().parents[1]
    data_dir = (root / args.data_dir).resolve()
    con = duckdb.connect('md:', config={'motherduck_token': token})
    safe_database = '"' + args.database.replace('"', '""') + '"'
    con.execute(f'CREATE DATABASE IF NOT EXISTS {safe_database}')
    con.execute(f'USE {safe_database}')

    if args.basemap_only:
        sql = (root / 'sql' / '00_schema.sql').read_text(encoding='utf-8')
        con.execute(qualify_sql(sql, safe_database))
        persist_basemap_geojson(con, safe_database, root)
        rows = con.execute(f'SELECT COUNT(*), SUM(length(geojson)) FROM {safe_database}.what_the_duck.basemap_geojson;').fetchone()
        print(f'Basemap-only load complete: rows={rows[0]}, bytes={rows[1]}')
        return

    if args.photos_only:
        sql = (root / 'sql' / '00_schema.sql').read_text(encoding='utf-8')
        con.execute(qualify_sql(sql, safe_database))
        photo_versions = {version.strip() for version in args.photo_versions.split(',') if version.strip()}
        persist_photo_thumbnails(
            con,
            safe_database,
            root,
            per_species=args.photo_limit_per_species,
            sleep_seconds=args.photo_sleep,
            species_limit=args.photo_species_limit,
            versions=photo_versions or None,
        )
        rows = con.execute(f'SELECT COUNT(*), COUNT(DISTINCT scientific_name) FROM {safe_database}.what_the_duck.photo_thumbs;').fetchone()
        print(f'Photos-only load complete: rows={rows[0]}, species={rows[1]}')
        return

    if args.smoke_only:
        smoke_checks(con, safe_database)
        return

    for sql_file in ['00_schema.sql', '01_seed_from_csv.sql', '04_views.sql']:
        sql = (root / 'sql' / sql_file).read_text(encoding='utf-8')
        sql = sql.replace('${DATA_DIR}', str(data_dir).replace("'", "''"))
        sql = qualify_sql(sql, safe_database)
        con.execute(sql)
        print(f'Ran {sql_file}')

    hydrate_release_taxon_keys_from_manifest(con, safe_database, root)
    persist_basemap_geojson(con, safe_database, root)

    embedding_mode = 'motherduck' if args.run_embeddings else args.embedding_mode
    if embedding_mode == 'motherduck':
        persist_motherduck_embeddings(con, safe_database)
        persist_umap_projection(con, safe_database)
    elif embedding_mode == 'skip':
        print('Skipped embedding persistence.')

    if args.load_photos:
        photo_versions = {version.strip() for version in args.photo_versions.split(',') if version.strip()}
        persist_photo_thumbnails(
            con,
            safe_database,
            root,
            per_species=args.photo_limit_per_species,
            sleep_seconds=args.photo_sleep,
            species_limit=args.photo_species_limit,
            versions=photo_versions or None,
        )

    smoke_checks(con, safe_database)
    print('Done. The pond is loaded.')


if __name__ == '__main__':
    main()
