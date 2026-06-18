#!/usr/bin/env python3
"""Build a local DuckDB database from seed CSVs.

This is useful for validating SQL locally before loading the same tables into MotherDuck.
Run through: uv run --no-project --with-requirements requirements.txt python scripts/build_seed_database.py
"""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', default='what_the_duck.duckdb', help='Output DuckDB database path')
    parser.add_argument('--data-dir', default='data/seed', help='Seed CSV directory')
    args = parser.parse_args()

    try:
        import duckdb
    except ImportError as exc:
        raise SystemExit('Missing dependency. Run through: uv run --no-project --with-requirements requirements.txt ...') from exc

    root = Path(__file__).resolve().parents[1]
    db_path = Path(args.database)
    data_dir = (root / args.data_dir).resolve()

    con = duckdb.connect(str(db_path))
    for sql_file in ['00_schema.sql', '01_seed_from_csv.sql', '04_views.sql']:
        sql = (root / 'sql' / sql_file).read_text(encoding='utf-8')
        sql = sql.replace('${DATA_DIR}', str(data_dir).replace("'", "''"))
        con.execute(sql)

    release_count = con.execute('SELECT COUNT(*) FROM what_the_duck.duckdb_releases').fetchone()[0]
    entity_count = con.execute('SELECT COUNT(*) FROM what_the_duck.semantic_entities').fetchone()[0]
    stage_count = con.execute('SELECT COUNT(*) FROM what_the_duck.release_embedding_stages').fetchone()[0]
    print(f'Created {db_path} with {release_count} releases, {entity_count} entities, {stage_count} embedding stages.')


if __name__ == '__main__':
    main()
