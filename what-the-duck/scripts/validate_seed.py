#!/usr/bin/env python3
"""Basic seed-data validation. Because even duck jokes need constraints."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_CONSERVATION_CODES = {'LC', 'NT', 'VU', 'EN', 'CR', 'EW', 'EX', 'DD', 'NE', 'FICTIONAL'}


def rows(name: str):
    with (ROOT / 'data' / 'seed' / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main() -> None:
    releases = rows('duckdb_releases.csv')
    stages = rows('release_embedding_stages.csv')
    entities = rows('semantic_entities.csv')
    conservation = rows('species_conservation_status.csv')
    fun_facts = rows('species_fun_facts.csv')
    assert len(releases) == 25, f'Expected 25 codenamed releases, found {len(releases)}'
    versions = {r['version'] for r in releases}
    release_species = {r['scientific_name'] for r in releases}
    conservation_species = {r['scientific_name'] for r in conservation}
    fun_fact_species = {r['scientific_name'] for r in fun_facts}
    assert all(r['codename'] for r in releases), 'Every release must have a codename'
    assert all(r['scientific_name'] for r in releases), 'Every release must have scientific_name text'
    assert len(conservation) == len(releases), 'Every release species needs one conservation-status row'
    assert conservation_species == release_species, 'Conservation status species mismatch release species'
    assert len(conservation_species) == len(conservation), 'Conservation status rows must be unique per species'
    assert len(fun_facts) == len(releases), 'Every release species needs one fun-fact row'
    assert fun_fact_species == release_species, 'Fun fact species mismatch release species'
    assert len(fun_fact_species) == len(fun_facts), 'Fun fact rows must be unique per species'
    for fact in fun_facts:
        assert fact['fact_text'], f'Missing fun fact text for {fact["scientific_name"]}'
        assert fact['source_label'], f'Missing fun fact source label for {fact["scientific_name"]}'
        assert fact['source_url'].startswith('https://'), f'Fun fact needs an HTTPS source URL: {fact["scientific_name"]}'
        assert 'utm_source=chatgpt.com' not in fact['source_url'], (
            f'Fun fact source URL should not include chat-tracking params: {fact["scientific_name"]}'
        )
    for status in conservation:
        code = status['status_code']
        authority = status['status_authority']
        source_url = status['source_url']
        assert code in VALID_CONSERVATION_CODES, f'Unexpected conservation status code: {code}'
        assert status['status_label'], f'Missing conservation status label for {status["scientific_name"]}'
        assert authority in {'IUCN Red List', 'Curated atlas label'}, f'Unexpected status authority: {authority}'
        assert status['source_citation'], f'Missing source citation for {status["scientific_name"]}'
        assert status['accessed_on'], f'Missing access date for {status["scientific_name"]}'
        if authority == 'IUCN Red List':
            assert source_url.startswith('https://www.iucnredlist.org/species/'), (
                f'IUCN status row must link to IUCN species page: {status["scientific_name"]}'
            )
        else:
            assert code in {'EX', 'FICTIONAL'}, f'Curated statuses must be extinct or fictional: {status["scientific_name"]}'
    assert len(stages) == len(releases) * 5, 'Each release should have five embedding stages'
    assert {s['version'] for s in stages} == versions, 'Stage versions mismatch release versions'
    assert any(e['label'] == 'DuckLake' for e in entities), 'DuckLake landmark missing'
    assert any(e['label'] == 'Peking Duck' for e in entities), 'Peking Duck decoy missing'
    assert any(e['label'] == '0x1f986 🦆' for e in entities), '0x1f986 Easter egg missing'
    print('Seed validation passed. The pond is coherent enough for frontend work.')


if __name__ == '__main__':
    main()
