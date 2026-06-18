#!/usr/bin/env python3
"""Create or update the Duckmaxxing Dive in MotherDuck.

Requires:
  uv run --no-project --with-requirements requirements.txt
  export MOTHERDUCK_TOKEN=...

If dives/what-the-duck/dive_metadata.json contains an id, this updates content.
Otherwise it creates a new Dive and writes the returned id back to metadata.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from datetime import datetime, timezone


def sql_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', default='what_the_duck_db')
    parser.add_argument('--dive-dir', default='dives/what-the-duck')
    parser.add_argument('--title', default='Duckmaxxing')
    parser.add_argument('--description', default='Tracing how wild ducks turn into digital ducks semantically.')
    args = parser.parse_args()

    token = os.getenv('MOTHERDUCK_TOKEN') or os.getenv('motherduck_token')
    if not token:
        raise SystemExit('Set MOTHERDUCK_TOKEN or motherduck_token first.')

    try:
        import duckdb
    except ImportError as exc:
        raise SystemExit('Missing dependency. Run through: uv run --no-project --with-requirements requirements.txt ...') from exc

    root = Path(__file__).resolve().parents[1]
    dive_dir = root / args.dive_dir
    tsx_path = dive_dir / 'what-the-duck.tsx'
    metadata_path = dive_dir / 'dive_metadata.json'

    content = tsx_path.read_text(encoding='utf-8')
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    dive_id = metadata.get('id', '').strip()

    con = duckdb.connect('md:', config={'motherduck_token': token})
    safe_database = '"' + args.database.replace('"', '""') + '"'
    con.execute(f'CREATE DATABASE IF NOT EXISTS {safe_database}')
    con.execute(f'USE {safe_database}')
    if dive_id:
        sql = f"""
        SELECT version, created_at
        FROM MD_UPDATE_DIVE_CONTENT(
          id := '{dive_id}'::UUID,
          content := {sql_literal(content)},
          description := {sql_literal('Update Duckmaxxing Dive')},
          api_version := 1
        );
        """
        result = con.execute(sql).fetchone()
        metadata.update({
            'id': dive_id,
            'url': f'https://app.motherduck.com/dives/{dive_id}',
            'title': args.title,
            'description': args.description,
            'database': args.database,
            'current_version': str(result[0]) if result else metadata.get('current_version', ''),
            'updated_at': datetime.now(timezone.utc).isoformat(),
            'requiredResources': metadata.get('requiredResources', []),
        })
        metadata_path.write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
        print(f'Updated Dive: https://app.motherduck.com/dives/{dive_id}')
    else:
        sql = f"""
        SELECT id, title, current_version
        FROM MD_CREATE_DIVE(
          title := {sql_literal(args.title)},
          description := {sql_literal(args.description)},
          content := {sql_literal(content)},
          api_version := 1
        );
        """
        result = con.execute(sql).fetchone()
        new_id = str(result[0])
        metadata.update({
            'id': new_id,
            'url': f'https://app.motherduck.com/dives/{new_id}',
            'title': str(result[1]) if result and len(result) > 1 else args.title,
            'description': args.description,
            'database': args.database,
            'current_version': str(result[2]) if result and len(result) > 2 else '',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'requiredResources': metadata.get('requiredResources', []),
        })
        metadata_path.write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
        print(f'Created Dive: https://app.motherduck.com/dives/{new_id}')


if __name__ == '__main__':
    main()
