#!/usr/bin/env python3
"""Render sql/05_create_dive.sql from dive/DuckWorthDive.jsx.

Useful when you want to copy/paste a single SQL file into MotherDuck instead of using
scripts/load_to_motherduck.py --create-dive.
"""
from __future__ import annotations

from pathlib import Path


def sql_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    component = (root / "dive" / "DuckWorthDive.jsx").read_text(encoding="utf-8")
    out = root / "sql" / "05_create_dive.sql"
    sql = f"""-- Create the DuckWorth Dive from SQL.
-- Run after loading data, creating embeddings, creating marts, and creating macros.
-- Dives functions execute server-side on MotherDuck and are public preview.

SELECT id, title, current_version, created_at
FROM MD_CREATE_DIVE(
  title = 'DuckWorth',
  description = 'A semantic sales lens powered by MotherDuck: find products by meaning, measure what they are worth.',
  content = {sql_literal(component)},
  api_version = 1
);
"""
    out.write_text(sql, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
