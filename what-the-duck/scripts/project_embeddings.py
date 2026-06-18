#!/usr/bin/env python3
"""Project persisted embeddings into 2D coordinates.

Preferred production workflow:
  1. Generate MotherDuck embeddings in SQL.
  2. Export vectors to CSV/Parquet.
  3. Run this script to produce x/y coordinates.
  4. Load coordinates back into MotherDuck.

This helper expects real persisted embedding vectors. The production loader already
runs UMAP and persists coordinates after MotherDuck embedding generation.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import umap  # type: ignore


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def parse_vector(value: str):
    if not value:
        return None
    value = value.strip()
    try:
        if value.startswith('['):
            return np.array(json.loads(value), dtype=float)
        return np.array([float(x) for x in value.split(',')], dtype=float)
    except Exception:
        return None


def umap2(x: np.ndarray) -> np.ndarray:
    if len(x) == 1 or np.allclose(x, x[0]):
        coords = np.zeros((len(x), 2), dtype=float)
    else:
        reducer = umap.UMAP(
            n_components=2,
            n_neighbors=min(24, max(2, len(x) - 1)),
            min_dist=0.28,
            spread=1.7,
            metric='cosine',
            random_state=42,
            init='random',
        )
        coords = np.asarray(reducer.fit_transform(x), dtype=float)
    coords = coords - coords.mean(axis=0, keepdims=True)
    scale = np.abs(coords).max() or 1.0
    return coords / scale


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--release-stages', default='data/seed/release_embedding_stages.csv')
    ap.add_argument('--semantic-entities', default='data/seed/semantic_entities.csv')
    ap.add_argument('--out', default='data/processed/projected_coordinates.csv')
    args = ap.parse_args()

    stage_rows = read_csv(Path(args.release_stages))
    entity_rows = read_csv(Path(args.semantic_entities))

    records = []
    for r in stage_rows:
        records.append({
            'kind': 'release_stage',
            'id': f"stage:{r['version']}:{r['stage_name']}",
            'text': r.get('embedded_text', ''),
            'vector': parse_vector(r.get('embedding', '')),
        })
    for r in entity_rows:
        records.append({
            'kind': r.get('entity_class', 'semantic_entity'),
            'id': r['entity_id'],
            'text': r.get('rich_context') or r.get('short_context') or r.get('label'),
            'vector': parse_vector(r.get('embedding_rich', '')),
        })

    vectors = [r['vector'] for r in records]
    if all(v is not None for v in vectors):
        coords = umap2(np.vstack(vectors))
        method = 'umap_on_vectors'
    else:
        missing = sum(v is None for v in vectors)
        raise SystemExit(f'Cannot project: {missing} records are missing persisted embedding vectors.')

    out_rows = []
    for r, xy in zip(records, coords):
        out_rows.append({'id': r['id'], 'kind': r['kind'], 'x_umap': round(float(xy[0]), 6), 'y_umap': round(float(xy[1]), 6), 'projection_method': method})

    write_csv(Path(args.out), out_rows)
    print(f'Wrote {len(out_rows)} projected coordinates to {args.out} using {method}.')


if __name__ == '__main__':
    main()
