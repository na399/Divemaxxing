#!/usr/bin/env python3
"""Request or fetch GBIF occurrence data for codenamed DuckDB release species.

This script prepares accurate occurrence data. It does not ship GBIF records in this repo.
GBIF downloads require a GBIF username, password, and notification email.

Typical usage:
  export GBIF_USER=...
  export GBIF_PASSWORD=...
  export GBIF_EMAIL=you@example.org
  python scripts/fetch_gbif.py request --release-csv data/seed/duckdb_releases.csv --out data/gbif/download_requests.json

Then wait for downloads, fetch Parquet ZIPs from GBIF, and point sql/03_spatial_geo.sql at them.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import requests

GBIF = 'https://api.gbif.org/v1'


def gbif_headers() -> dict[str, str]:
    email = os.getenv('GBIF_EMAIL', '').strip()
    suffix = f' ({email})' if email else ''
    return {'User-Agent': f'what-the-duck-divemaxxing/0.1{suffix}'}


def read_releases(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def species_match(name: str) -> dict[str, Any]:
    url = f'{GBIF}/species/match?{urlencode({"name": name, "rank": "SPECIES"})}'
    r = requests.get(url, headers=gbif_headers(), timeout=30)
    r.raise_for_status()
    return r.json()


def occurrence_search(params: dict[str, Any]) -> dict[str, Any]:
    r = requests.get(f'{GBIF}/occurrence/search', params=params, headers=gbif_headers(), timeout=60)
    r.raise_for_status()
    return r.json()


def request_download(taxon_key: int, user: str, password: str, email: str, fmt: str = 'SIMPLE_PARQUET') -> str:
    payload = {
        'creator': user,
        'notification_address': [email],
        'format': fmt,
        'predicate': {
            'type': 'and',
            'predicates': [
                {'type': 'equals', 'key': 'TAXON_KEY', 'value': str(taxon_key)},
                {'type': 'equals', 'key': 'HAS_COORDINATE', 'value': 'true'},
                {'type': 'equals', 'key': 'HAS_GEOSPATIAL_ISSUE', 'value': 'false'},
            ],
        },
    }
    r = requests.post(f'{GBIF}/occurrence/download/request', json=payload, auth=(user, password), headers=gbif_headers(), timeout=60)
    r.raise_for_status()
    return r.text.strip()


def command_match(args: argparse.Namespace) -> None:
    releases = read_releases(Path(args.release_csv))
    results = []
    for rel in releases:
        if rel.get('taxonomy_match_status') != 'matched_living_species':
            continue
        name = rel['scientific_name']
        match = species_match(name)
        results.append({'version': rel['version'], 'codename': rel['codename'], 'scientific_name': name, 'match': match})
        print(f"{rel['version']} {rel['codename']}: {name} -> {match.get('usageKey')} {match.get('status')}")
        time.sleep(args.sleep)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding='utf-8')


def command_request(args: argparse.Namespace) -> None:
    user = os.getenv('GBIF_USER')
    password = os.getenv('GBIF_PASSWORD')
    email = os.getenv('GBIF_EMAIL')
    if not all([user, password, email]):
        raise SystemExit('Set GBIF_USER, GBIF_PASSWORD, and GBIF_EMAIL first.')

    releases = read_releases(Path(args.release_csv))
    requests_out = []
    for rel in releases:
        if rel.get('taxonomy_match_status') != 'matched_living_species':
            continue
        match = species_match(rel['scientific_name'])
        taxon_key = match.get('usageKey')
        if not taxon_key:
            print(f"No GBIF match for {rel['version']} {rel['scientific_name']}")
            continue
        download_key = request_download(int(taxon_key), user, password, email, fmt=args.format)
        row = {
            'version': rel['version'],
            'codename': rel['codename'],
            'scientific_name': rel['scientific_name'],
            'gbif_taxon_key': taxon_key,
            'download_key': download_key,
            'download_url': f'https://www.gbif.org/occurrence/download/{download_key}',
        }
        print(json.dumps(row, ensure_ascii=False))
        requests_out.append(row)
        time.sleep(args.sleep)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(requests_out, indent=2, ensure_ascii=False), encoding='utf-8')


def command_status(args: argparse.Namespace) -> None:
    data = json.loads(Path(args.requests_json).read_text(encoding='utf-8'))
    for row in data:
        key = row['download_key']
        r = requests.get(f'{GBIF}/occurrence/download/{key}', headers=gbif_headers(), timeout=30)
        r.raise_for_status()
        status = r.json()
        print(f"{row['version']} {row['codename']} {key}: {status.get('status')} {status.get('downloadLink')}")


def country_name_for(code: str, records: list[dict[str, Any]]) -> str:
    for row in records:
        if row.get('countryCode') == code and row.get('country'):
            return str(row['country'])
    return code


def numeric_or_blank(value: Any) -> str:
    if value is None:
        return ''
    return str(value)


def command_occurrences(args: argparse.Namespace) -> None:
    releases = read_releases(Path(args.release_csv))
    point_limit = min(max(args.point_limit, 1), 300)
    country_limit = min(max(args.country_limit, 1), 50)
    map_rows: list[dict[str, Any]] = []
    country_rows: list[dict[str, Any]] = []
    manifest: list[dict[str, Any]] = []

    for rel in releases:
        if rel.get('taxonomy_match_status') != 'matched_living_species':
            continue

        taxon_key = rel.get('gbif_taxon_key', '').strip()
        match: dict[str, Any] | None = None
        if not taxon_key:
            match = species_match(rel['scientific_name'])
            taxon_key = str(match.get('usageKey') or '')
            time.sleep(args.sleep)
        if not taxon_key:
            print(f"Skip {rel['version']} {rel['codename']}: no GBIF taxon key")
            continue

        base_params = {
            'taxon_key': taxon_key,
            'has_coordinate': 'true',
            'has_geospatial_issue': 'false',
        }
        points_payload = occurrence_search({
            **base_params,
            'limit': point_limit,
        })
        time.sleep(args.sleep)
        records = points_payload.get('results', [])

        country_payload = occurrence_search({
            **base_params,
            'limit': 0,
            'facet': 'country',
            'facetLimit': country_limit,
        })
        time.sleep(args.sleep)

        for rec in records:
            lat = rec.get('decimalLatitude')
            lon = rec.get('decimalLongitude')
            if lat is None or lon is None:
                continue
            country = rec.get('country') or rec.get('countryCode') or ''
            map_rows.append({
                'version': rel['version'],
                'codename': rel['codename'],
                'scientific_name': rel['scientific_name'],
                'common_name': rel['common_name'],
                'country_name': country,
                'lat': lat,
                'lon': lon,
                'n_records': 1,
                'point_type': 'gbif_occurrence_sample',
                'label': f"{rel['common_name']} · {country}",
            })

        records_by_country: dict[str, list[dict[str, Any]]] = {}
        for rec in records:
            code = rec.get('countryCode')
            if code:
                records_by_country.setdefault(str(code), []).append(rec)

        facets = country_payload.get('facets') or []
        counts = facets[0].get('counts', []) if facets else []
        for item in counts[:country_limit]:
            code = str(item.get('name') or '')
            sample = records_by_country.get(code, [])
            years = [int(r['year']) for r in sample if str(r.get('year') or '').isdigit()]
            lons = [float(r['decimalLongitude']) for r in sample if r.get('decimalLongitude') is not None]
            lats = [float(r['decimalLatitude']) for r in sample if r.get('decimalLatitude') is not None]
            country_rows.append({
                'version': rel['version'],
                'codename': rel['codename'],
                'scientific_name': rel['scientific_name'],
                'common_name': rel['common_name'],
                'country_code': code,
                'country_name': country_name_for(code, sample),
                'occurrence_count': item.get('count', 0),
                'first_year': min(years) if years else '',
                'latest_year': max(years) if years else '',
                'centroid_lon': sum(lons) / len(lons) if lons else '',
                'centroid_lat': sum(lats) / len(lats) if lats else '',
                'summary_note': 'GBIF occurrence search facet; centroid and years use bounded sampled records.',
            })

        manifest.append({
            'version': rel['version'],
            'codename': rel['codename'],
            'scientific_name': rel['scientific_name'],
            'gbif_taxon_key': int(taxon_key),
            'gbif_count': points_payload.get('count'),
            'sampled_points': len(records),
            'country_facets': len(counts),
            'match': match,
        })
        print(f"{rel['version']} {rel['codename']}: sampled {len(records)} points, {len(counts)} country facets")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / 'species_map_points_sample.csv', map_rows, [
        'version', 'codename', 'scientific_name', 'common_name', 'country_name',
        'lat', 'lon', 'n_records', 'point_type', 'label',
    ])
    write_csv(out_dir / 'species_country_summary_sample.csv', country_rows, [
        'version', 'codename', 'scientific_name', 'common_name', 'country_code',
        'country_name', 'occurrence_count', 'first_year', 'latest_year',
        'centroid_lon', 'centroid_lat', 'summary_note',
    ])
    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Wrote {len(map_rows)} map points and {len(country_rows)} country summary rows.")


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(required=True)

    p = sub.add_parser('match')
    p.add_argument('--release-csv', default='data/seed/duckdb_releases.csv')
    p.add_argument('--out', default='data/gbif/species_matches.json')
    p.add_argument('--sleep', type=float, default=0.2)
    p.set_defaults(func=command_match)

    p = sub.add_parser('request')
    p.add_argument('--release-csv', default='data/seed/duckdb_releases.csv')
    p.add_argument('--out', default='data/gbif/download_requests.json')
    p.add_argument('--format', default='SIMPLE_PARQUET')
    p.add_argument('--sleep', type=float, default=1.0)
    p.set_defaults(func=command_request)

    p = sub.add_parser('status')
    p.add_argument('--requests-json', default='data/gbif/download_requests.json')
    p.set_defaults(func=command_status)

    p = sub.add_parser('occurrences')
    p.add_argument('--release-csv', default='data/seed/duckdb_releases.csv')
    p.add_argument('--out-dir', default='data/seed')
    p.add_argument('--manifest', default='data/gbif/occurrence_manifest.json')
    p.add_argument('--point-limit', type=int, default=80, help='GBIF occurrence rows per living species; capped at 300')
    p.add_argument('--country-limit', type=int, default=8, help='Country facet rows per living species')
    p.add_argument('--sleep', type=float, default=1.5, help='Seconds to sleep between GBIF requests')
    p.set_defaults(func=command_occurrences)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
