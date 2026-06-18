#!/usr/bin/env python3
"""Basic seed-data validation. Because even duck jokes need constraints."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name: str):
    with (ROOT / 'data' / 'seed' / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main() -> None:
    releases = rows('duckdb_releases.csv')
    stages = rows('release_embedding_stages.csv')
    entities = rows('semantic_entities.csv')
    assert len(releases) == 25, f'Expected 25 codenamed releases, found {len(releases)}'
    versions = {r['version'] for r in releases}
    assert all(r['codename'] for r in releases), 'Every release must have a codename'
    assert all(r['scientific_name'] for r in releases), 'Every release must have scientific_name text'
    assert len(stages) == len(releases) * 5, 'Each release should have five embedding stages'
    assert {s['version'] for s in stages} == versions, 'Stage versions mismatch release versions'
    assert any(e['label'] == 'DuckLake' for e in entities), 'DuckLake landmark missing'
    assert any(e['label'] == 'Peking Duck' for e in entities), 'Peking Duck decoy missing'
    assert any(e['label'] == '0x1f986 🦆' for e in entities), '0x1f986 Easter egg missing'
    print('Seed validation passed. The pond is coherent enough for frontend work.')


if __name__ == '__main__':
    main()
