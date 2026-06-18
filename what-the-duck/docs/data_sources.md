# Data sources

## DuckDB release codenames

Primary source: DuckDB release calendar.

Use it for:

- version
- release date
- codename
- scientific name / named-after taxon
- codename policy

DuckDB says larger features are introduced in minor versions while patch versions mostly contain bug fixes. The release calendar also notes that all releases from 0.2.2 through 0.3.3 received codenames, while since 0.4.0 only major/minor versions get codenames.

## DuckDB release feature summaries

Primary sources:

- DuckDB release blog posts
- GitHub release notes for older versions

Curate summaries manually into compact text under 2048 characters so MotherDuck `embedding()` will not truncate important details.

## Taxonomy and common names

Recommended sources:

- eBird/Clements checklist for common names and range descriptions
- GBIF Species API for scientific-name matching and taxon keys

## Occurrence data

Recommended source: GBIF occurrence downloads.

Production filter recommendations:

```text
HAS_COORDINATE = true
HAS_GEOSPATIAL_ISSUE = false
TAXON_KEY = resolved taxon key
```

Use `SIMPLE_PARQUET` when available because DuckDB and MotherDuck can query Parquet directly.

## Base map

Recommended source: Natural Earth Admin 0 countries.

Natural Earth is public-domain and available at multiple scales.

## Optional range polygons

BirdLife/IUCN range polygons are better for expert range maps, but access/licensing is more involved. Use GBIF first for a competition build.

## Map caveat to show in the Dive

> GBIF points show recorded occurrences, not full ecological range. Observation density reflects data availability and observer effort. No ducks were harmed, but sampling bias definitely waddled in.
