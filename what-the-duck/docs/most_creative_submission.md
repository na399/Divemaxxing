# Duckmaxxing: Most Creative Submission Packet

## Live Dive

- **Title:** Duckmaxxing
- **Tagline:** Tracing how wild ducks turn into digital ducks semantically.
- **Live URL:** https://app.motherduck.com/dives/823db4d1-48f2-4144-8008-37fdff4e7d8b
- **Verified live version:** 23
- **Category focus:** Divemaxxing Category 2, Most Creative.

## One-Sentence Pitch

Duckmaxxing is a semantic field guide where DuckDB release names migrate from wild duck taxonomy through GBIF geography into database infrastructure, using MotherDuck embeddings, UMAP, SQL receipts, and a Dive UI that behaves like a playful field notebook.

## Why It Fits Most Creative

### Originality

Duckmaxxing turns release codenames into a living semantic migration story. A release name starts as a word, becomes a Latin species, picks up habitat and geography, then drifts toward release notes and DuckDB ecosystem landmarks. The central artifact is not a generic chart: it is a **Duck Migration Map**, a **Semantic Passport**, and **Wildest Migration Postcards** that stamp each release through five embedding contexts.

### Ambition

The Dive combines several surfaces that normally live in separate demos:

- DuckDB release history and feature summaries.
- MotherDuck-generated persisted `embedding()` vectors.
- Local UMAP projection from those generated vectors.
- GBIF occurrence samples and country summaries.
- Natural Earth basemap GeoJSON stored in MotherDuck.
- GBIF CC-licensed photo thumbnails stored as Dive-safe data URLs.
- A semantic landmark layer with DuckDB, MotherDuck, DuckLake, Quack, `0x1f986`, species, cuisine, and ecosystem anchors.
- SQL drawers that show how the semantic and geospatial pieces are produced.

### Execution

The creative concept is backed by live MotherDuck data, not static art. The **Creative Evidence Ledger** queries row counts from MotherDuck so judges can see the data landing in the same artifact:

- release codenames
- embedding stamps
- semantic landmarks
- GBIF occurrence points
- CC duck photos
- UMAP projected rows

The **Semantic Passport** also uses real selected-release UMAP coordinates and nearest semantic landmarks from `v_semantic_map`, so the playful passport is still computed from persisted embeddings.

The **Semantic Customs Interview** computes the selected release’s largest stage-to-stage UMAP hop from `release_embedding_stages`, turning the migration path into a release-specific border crossing instead of a fixed explanation.

The **Semantic Migration Radar** lets judges switch among persisted preset query embeddings and inspect raw `array_cosine_similarity(q.query_embedding, s.embedding_rich)` matches across release stages and semantic landmarks. It is vector search inside the Dive, not a keyword-routed demo.

The **Wildest Migration Postcards** compute route distance across the persisted five-stage UMAP path and surface the six releases with the most dramatic semantic drift.

The **Judge’s Field Card** makes the scoring argument visible inside the Dive: originality, ambition, and execution each point to inspectable artifacts instead of asking judges to infer the rubric fit from the joke alone.

## Recommended Submission Description

Duckmaxxing traces how wild ducks turn into digital ducks semantically. DuckDB release codenames are treated as migrating entities: first just names, then Latin taxa, then real birds with geography, then release-note context, and finally database infrastructure. The Dive uses MotherDuck `embedding()` outputs persisted as vectors, local UMAP coordinates, GBIF occurrence data, CC-licensed GBIF photos stored as data URLs, and a Natural Earth basemap stored in MotherDuck. The result is part semantic atlas, part field guide, part release-history museum.

The main interaction is a Duck Migration Map. Selecting a release shows its five-stage embedding route, a real duck photo and field note, a world mini map, and a Semantic Passport stamped with UMAP coordinates and nearest semantic landmarks. Wildest Migration Postcards turn the largest UMAP route distances into a small exhibit of the strangest semantic journeys. The Creative Evidence Ledger exposes live SQL receipts so the judges can verify that the joke has data behind it.

## Verification Checklist

- `uv run --no-project --with-requirements requirements.txt python scripts/validate_seed.py`
- `uv run --no-project --with-requirements requirements.txt --with pytest python -m pytest tests -q`
- `pnpm -C .dive-preview run build`
- `uv run --no-project --with-requirements requirements.txt python scripts/load_motherduck.py --database what_the_duck_db --smoke-only`
- `make verify-submission` writes a timestamped Markdown and JSON proof packet plus a rendered preview screenshot under `../temp/duckmaxxing-submission/`.
- Latest proof packet generated locally: `temp/duckmaxxing-submission/duckmaxxing-verification-20260617T225722Z.md`.
- Latest rendered preview screenshot: `temp/duckmaxxing-submission/duckmaxxing-rendered-preview-20260617T225722Z.png`.
- Browser check live Dive version selector shows `v23`.

## Manual Gallery Notes

- Submit manually; scripts do not submit to the gallery.
- Copy-ready submission sheet: `docs/gallery_submission_final.md`.
- Use the live URL above.
- Suggested category emphasis: **Most Creative**.
- Mention that GBIF occurrence points are observations, not full species ranges.
- Mention that UMAP is a 2D projection of MotherDuck-generated embeddings, so distances are interpretive rather than biological taxonomy.
