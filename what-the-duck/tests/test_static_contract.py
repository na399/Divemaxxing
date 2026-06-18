from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_dive_uses_storytelling_semantic_migration_layout() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")

    assert 'const WTD = \'"what_the_duck_db".what_the_duck\'' in source
    assert "export const REQUIRED_DATABASES = [" in source
    assert 'type: "share"' in source
    assert 'path: "md:_share/what_the_duck_db/16d66ae7-b98a-4fe7-beda-1169c4839e6b"' in source
    assert 'alias: "what_the_duck_db"' in source
    assert "function SemanticMigrationMap" in source
    assert "function selectBackgroundLabels" in source
    assert "function boxesOverlap" in source
    assert "labelPriority" in source
    assert "Duck Migration Map" in source
    assert "Selected Release" in source
    assert "Mini Map" in source
    assert "Codename" in source
    assert "Scientific name" in source
    assert "Wild Duck" in source
    assert "DuckDB version" in source
    assert "Release note" in source
    for stale_stage_label in ["Name only", "Bird context", "Release context", "Feature context"]:
        assert stale_stage_label not in source
    for glyph in ["●", "○", "◆", "→", "▣"]:
        assert glyph in source
    assert "semantic zone boundary" not in source
    assert ">Taxonomy Pond<" not in source
    assert ">Cuisine Marsh<" not in source
    assert "DuckDB Ecosystem</text>" not in source
    for stale in ["Ask the Pond", "Duckmarks", "The Duck in the Bytes"]:
        assert stale not in source


def test_dive_keeps_all_spec_panels() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")

    assert "Duckmaxxing" in source
    assert "Tracing how wild ducks turn into digital ducks semantically." in source
    assert 'const HERO_DUCK_FIGURE = "data:image/png;base64,' in source
    assert 'className="hero-figure"' in source
    assert "hero-badge" not in source
    for title in [
        "Release Aviary",
        "Duck Migration Map",
        "Selected Release",
        "Under the Feathers of Duckmaxxing",
    ]:
        assert title in source
    for chip in ["real embeddings", "UMAP projection", "Semantic migration"]:
        assert chip in source
    assert "basemap_geojson" in source
    assert "photo_thumbs" in source
    assert "function SpeciesStoryCard" in source
    assert "function duckObservationNote" in source
    assert "GBIF contributors" in source
    assert "report sightings of {release.common_name}" in source
    assert "is the real bird identity behind" not in source
    assert "Endemic to New Zealand; this is the release duck" not in source
    assert "GBIF observers" not in source
    assert "The occurrence preview is densest around" not in source
    assert "function CitationFooter" in source
    assert "citation-footer" in source
    assert "https://www.gbif.org/citation-guidelines" in source
    assert "function IUCNStatusBadge" in source
    assert "species-identity-row" in source
    assert "conservation_status_code" in source
    assert "conservation_source_url" in source
    assert "IUCN Red List citation information" in source
    assert "https://www.iucnredlist.org/about/citationinfo" in source
    assert "Version 2025-2" in source
    assert "Fossil and fictional badges are curated atlas labels" in source
    assert "GBIF.org (2026). GBIF-mediated occurrence records, species pages, and media metadata accessed via GBIF.org and the GBIF occurrence search API" in source
    assert "Accessed 18 June 2026" in source
    assert "Formal reuse should cite DOI-backed occurrence downloads or derived datasets following" in source
    assert "GBIF citation guidelines" in source
    assert "DOI-backed occurrence downloads or derived datasets" in source
    assert "Natural Earth 1:110m Land polygons" in source
    assert "https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/" in source
    assert "Top Places reported by GBIF contributors" in source
    assert 'preserveAspectRatio="none"' in source
    assert "aspect-ratio: 760 / 300" in source
    assert "Top places for {release?.codename" not in source
    assert "function ReleaseAviaryCarousel" in source
    assert "release-aviary-strip" in source
    assert "release-carousel" in source
    assert "plot-option-badges" in source
    assert "plot-option-toggle" in source
    assert "setShowEarlyPatchFlock" in source
    assert "setShowAllTrails" in source
    assert "isEarlyPatchVersion" in source
    assert "showAllTrails && trails.map" in source
    assert "showEarlyPatchFlock && earlyPatchPoints.map" in source
    assert "map-tooltip" in source
    assert "Pond ping" in source
    assert "core-stage-legend" in source
    assert "selectedStage={selectedStage}" in source
    assert "onSelectStage={setSelectedStage}" in source
    assert "Early patch flock on" in source
    assert "All semantic trails on" in source
    assert "grid-template-columns: minmax(0, 1.6fr) minmax(320px, 1fr)" in source
    assert ".panel-inspector {\n      order: -1;" in source
    assert ".panel-migration-map {\n      order: 0;" in source
    assert "height: 230px;" in source
    assert "control-strip" not in source
    assert "Animate Migration" not in source
    assert "Feature feather" not in source
    assert "function SemanticMigrationExplainer" in source
    assert "How this migration is made" in source
    for step_label in [
        "01 Embedding generation",
        "02 Model used",
        "03 Dimensionality reduction",
        "04 How points are plotted",
        "05 Migration meaning",
        "06 Why it is cool",
    ]:
        assert step_label in source
    assert "Embedding generation" in source
    assert "text-embedding-3-small" in source
    assert "512-dimensional FLOAT array" in source
    assert "Local Python UMAP" in source
    assert "Migration meaning" in source
    assert "Why it is cool" in source
    assert "selected-pill-row" in source
    assert "feature-tag-panel" not in source
    assert "The same duck migrated from taxonomy to infrastructure" not in source
    assert "tagsOf(release).map" in source
    assert "className=\"panel panel-release-list\"" not in source
    assert "const DUCK_PNGS = {" in source
    assert "function DuckDecor" in source
    assert "wtd-duck-decor" in source
    assert source.count("data:image/png;base64") >= 4
    for duck_class in ["duck-captain", "duck-sparkle", "duck-float", "duck-sleepy"]:
        assert duck_class in source
    assert "function SemanticPassport" in source
    assert "function PassportRoute" in source
    assert "function DriftDecoder" in source
    assert "Semantic Passport" in source
    assert "Semantic customs interview" in source
    assert "Largest border crossing" in source
    assert "hop_distance" in source
    assert "release_embedding_stages" in source
    assert "function SemanticMigrationRadar" in source
    assert "Semantic Migration Radar" in source
    assert "Preset vector search" in source
    assert source.index('className="panel panel-postcards"') < source.index('className="panel panel-radar"')
    assert "radar-hit-meta" in source
    assert "justify-content: flex-start" in source
    assert "semantic_query_presets" in source
    assert "preset_query_embeddings" in source
    assert "array_cosine_similarity(q.query_embedding, s.embedding_rich)" in source
    assert "<code>array_cosine_similarity(q.query_embedding, s.embedding_rich)</code>" in source
    assert "Raw `array_cosine_similarity" not in source
    assert "No keyword routing, no custom fallback" in source
    assert "Duckport control" in source
    assert "SEMANTIC VISA" not in source
    assert "formatCoord(stamp.x_umap)" not in source
    assert "pointer-events: none" in source
    assert "semanticPoints={scatterPoints}" in source
    assert "function nearestSemanticLandmarks" in source
    assert "Nearest-landmark crossing" in source
    assert "Math.hypot(Number(point.x_umap)" in source
    assert "stamp-landmark" in source
    assert source.index("<small>{stamp.embedded_text.slice") < source.index('className="stamp-landmark"')
    assert "margin-top: auto" in source
    assert "Semantic passport route from real UMAP coordinates" in source
    assert "passport-route-tooltip" in source
    assert "Pond passport" in source
    assert "onMouseEnter={() => setHoverTip" in source
    assert "Number(stamp.x_umap)" in source
    assert "Number(stamp.y_umap)" in source
    assert "passport-route-grid" in source
    assert "function EvidenceLedger" not in source
    assert "function JudgeFieldCard" not in source
    assert "Creative Evidence Ledger" not in source
    assert "Score receipts" not in source
    assert "Judge’s field card" not in source
    assert "15 PT SPECIMEN" not in source
    assert "make the joke inspectable" not in source
    assert "function FeatureRecorder" in source
    assert "FLIGHT_RECORDER_FEATURES" in source
    assert "inline-size: clamp(118px, 38%, 168px)" in source
    assert "MotherDuck AI SQL" in source
    assert "MotherDuck-specific preview surface" in source
    assert "DuckDB 1.5.0 Variegata introduced built-in GEOMETRY" in source
    assert "DuckDB 1.3.0 Ossivalis" in source
    assert "read_json + read_blob image bytes" in source
    assert "Dives as code" in source
    assert "GEO + image ingestion path" in source
    assert "VARIANT + lakehouse workflows" not in source
    assert "Encryption, MERGE, Iceberg writes" not in source
    assert "Multibyte delimiter / duck emoji CSV" not in source
    assert "SQL flight recorder" in source
    assert "Wildest Migration Postcards" in source
    assert "Computed drift exhibit" in source
    assert "function MigrationPostcards" in source
    assert "route_distance" in source
    assert "UMAP miles" in source
    assert "Duck field note" in source
    assert "duck-photo" in source
    assert "duck-photo-emoji" in source
    assert "🦆" in source
    assert "Oops! Duck has flown away :(" in source
    assert "Duck image placeholder" not in source
    assert "inspector-note" not in source
    assert "metric-stack" not in source
    assert "MetricRibbon" not in source
    assert "metric-ribbon" not in source
    assert "Duckness" not in source
    assert "function GeoJSONLandBackground" in source
    assert "function geojsonToSvgPaths" in source
    assert "world-land" in source
    assert "Focused occurrence extent" not in source
    assert "function mapBounds" not in source
    assert "function makeTicks" not in source


def test_basemap_geojson_is_loaded_from_data_file() -> None:
    source = read("scripts/load_motherduck.py")
    schema = read("sql/00_schema.sql")
    preview = read(".dive-preview/src/md-sdk.tsx")
    basemap = ROOT / "data/basemaps/ne_110m_land.geojson"

    assert basemap.exists()
    assert basemap.stat().st_size > 100_000
    assert "CREATE TABLE IF NOT EXISTS what_the_duck.basemap_geojson" in schema
    assert "def persist_basemap_geojson" in source
    assert "--basemap-only" in source
    assert "Basemap-only load complete" in source
    assert "ne_110m_land.geojson" in source
    assert "Persisted basemap GeoJSON" in source
    assert "basemap_geojson" in preview
    assert "ne_110m_land.geojson" in preview


def test_species_conservation_status_badges_are_seeded_and_joined() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")
    schema = read("sql/00_schema.sql")
    seed_sql = read("sql/01_seed_from_csv.sql")
    views = read("sql/04_views.sql")
    preview = read(".dive-preview/src/md-sdk.tsx")
    loader = read("scripts/load_motherduck.py")
    status_seed = read("data/seed/species_conservation_status.csv")

    assert "CREATE TABLE IF NOT EXISTS what_the_duck.species_conservation_status" in schema
    for column in [
        "scientific_name TEXT PRIMARY KEY",
        "status_code TEXT",
        "status_label TEXT",
        "status_authority TEXT",
        "source_url TEXT",
        "source_citation TEXT",
        "accessed_on DATE",
    ]:
        assert column in schema
    assert "species_conservation_status.csv" in seed_sql
    assert "LEFT JOIN what_the_duck.species_conservation_status cs" in views
    assert "cs.status_code AS conservation_status_code" in views
    assert "conservationStatusCSV" in preview
    assert "conservationStatusByScientificName" in preview
    assert "conservation statuses" in loader
    assert "Bucephala ossivalis,EX,Extinct,Curated atlas label" in status_seed
    assert "Anas nivis,FICTIONAL,Fictional,Curated atlas label" in status_seed
    assert "Tadorna variegata,LC,Least Concern,IUCN Red List,https://www.iucnredlist.org/species/22680015/265006165" in status_seed
    assert "Melanitta fusca,VU,Vulnerable,IUCN Red List" in status_seed
    assert "Oxyura leucocephala,EN,Endangered,IUCN Red List" in status_seed
    assert "Somateria mollissima,NT,Near Threatened,IUCN Red List" in status_seed
    assert "status-lc" in source
    assert "status-ex" in source
    assert "status-fictional" in source
    assert ".status-ex span" in source
    assert "background: #2f2841" in source
    assert "linear-gradient(135deg, #ffe7f3" in source


def test_species_fun_facts_are_seeded_joined_and_linked() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")
    schema = read("sql/00_schema.sql")
    seed_sql = read("sql/01_seed_from_csv.sql")
    views = read("sql/04_views.sql")
    preview = read(".dive-preview/src/md-sdk.tsx")
    loader = read("scripts/load_motherduck.py")
    fun_facts = read("data/seed/species_fun_facts.csv")

    assert "CREATE TABLE IF NOT EXISTS what_the_duck.species_fun_facts" in schema
    assert "species_fun_facts.csv" in seed_sql
    assert "LEFT JOIN what_the_duck.species_fun_facts ff" in views
    assert "ff.fact_text AS fun_fact_text" in views
    assert "ff.source_label AS fun_fact_source_label" in views
    assert "ff.source_url AS fun_fact_source_url" in views
    assert "speciesFunFactsCSV" in preview
    assert "funFactByScientificName" in preview
    assert "function parseCSVLine" in preview
    assert "fun_fact_text" in preview
    assert "species fun facts" in loader
    assert "duck-fun-fact" in source
    assert "duck-observation-note" in source
    assert "fact-citation-link" in source
    assert "Field fact:" not in source
    assert "fun_fact_source_url" in source
    assert "fun_fact_source_label" in source
    assert "?utm_source=chatgpt.com" not in fun_facts
    assert "https://www.allaboutbirds.org/guide/Mallard/overview" in fun_facts
    assert "https://www.guinnessworldrecords.com/world-records/118493-fastest-duck-%E2%80%93-in-flight" in fun_facts
    footer_source = source[source.index("function CitationFooter"):source.index("function LoadingDuck")]
    assert "All About Birds" not in footer_source


def test_preview_drops_creative_evidence_ledger_mock() -> None:
    preview = read(".dive-preview/src/md-sdk.tsx")

    assert "function evidenceRows" not in preview
    assert "Creative Evidence Ledger" not in preview


def test_preview_supports_wildest_migration_postcards() -> None:
    preview = read(".dive-preview/src/md-sdk.tsx")

    assert "function migrationPostcardRows" in preview
    assert "Math.hypot" in preview
    assert "route_distance" in preview
    assert "Release note" in preview


def test_preview_supports_selected_release_drift_decoder() -> None:
    preview = read(".dive-preview/src/md-sdk.tsx")

    assert "function driftDecoderRows" in preview
    assert "from_stage" in preview
    assert "to_stage" in preview
    assert "hop_distance" in preview
    assert "Math.hypot" in preview


def test_preview_supports_semantic_migration_radar() -> None:
    preview = read(".dive-preview/src/md-sdk.tsx")

    assert "semanticQueryPresets" in preview
    assert "function semanticRadarRows" in preview
    assert "preset_query_embeddings" in preview
    assert "v_semantic_search_index" in preview
    assert "extractPresetId" in preview


def test_gbif_photo_thumbnails_are_persisted_as_data_urls() -> None:
    source = read("scripts/load_motherduck.py")
    schema = read("sql/00_schema.sql")
    views = read("sql/04_views.sql")
    preview = read(".dive-preview/src/md-sdk.tsx")

    assert "CREATE TABLE IF NOT EXISTS what_the_duck.photo_thumbs" in schema
    for column in ["scientific_name TEXT", "data_url TEXT", "creator TEXT", "license TEXT"]:
        assert column in schema
    assert "r.gbif_taxon_key" in views
    assert "def persist_photo_thumbnails" in source
    assert "read_json(?)" in source
    assert "media_rows AS" in source
    assert "SELECT unnest(occ.media) AS media" in source
    assert "read_blob(" in source
    assert "'data:image/jpeg;base64,' || to_base64(content)" in source
    assert "--photos-only" in source
    assert "--photo-limit-per-species" in source
    assert "--photo-versions" in source
    assert "time.sleep(sleep_seconds)" in source
    assert "photo thumbnails" in source
    assert "photo_thumbs" in preview
    assert "previewDuckPhotoDataURL" in preview


def test_variegata_uses_curated_homepage_gbif_photo_first() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")
    loader = read("scripts/load_motherduck.py")
    featured = read("data/seed/featured_photo_sources.csv")

    assert "const FEATURED_PHOTO_SOURCES" in source
    assert '"Tadorna variegata": "https://inaturalist-open-data.s3.amazonaws.com/photos/605528565/small.jpg"' in source
    for scientific_name, photo_url in [
        ("Histrionicus histrionicus", "https://inaturalist-open-data.s3.amazonaws.com/photos/605140106/small.jpg"),
        ("Oxyura leucocephala", "https://inaturalist-open-data.s3.amazonaws.com/photos/605158629/small.jpg"),
        ("Oxyura ferruginea", "https://inaturalist-open-data.s3.amazonaws.com/photos/607299328/small.jpg"),
        ("Anas gibberifrons", "https://inaturalist-open-data.s3.amazonaws.com/photos/617710208/small.jpg"),
        ("Anas platyrhynchos", "https://inaturalist-open-data.s3.amazonaws.com/photos/604747163/small.jpg"),
        ("Somateria mollissima", "https://inaturalist-open-data.s3.amazonaws.com/photos/605393867/small.jpg"),
        ("Oxyura jamaicensis", "https://inaturalist-open-data.s3.amazonaws.com/photos/604865990/small.jpg"),
        ("Chenonetta jubata", "https://inaturalist-open-data.s3.amazonaws.com/photos/605727553/small.jpg"),
        ("Mergus serrator", "https://inaturalist-open-data.s3.amazonaws.com/photos/604651652/small.jpg"),
        ("Spatula clypeata", "https://inaturalist-open-data.s3.amazonaws.com/photos/605289480/small.jpg"),
    ]:
        assert f'"{scientific_name}": "{photo_url}"' in source
        assert f"{scientific_name},{photo_url}" in featured
    assert "ORDER BY CASE" in source
    assert "FEATURED_PHOTO_SOURCES[selectedRelease?.scientific_name" in source
    assert "def read_featured_photo_sources" in loader
    assert "featured_photo_sources.csv" in loader
    assert "is_preferred = thumb in preferred_sources" in loader
    assert "candidates.sort(key=lambda item: (item['source_url'] not in preferred_sources" in loader
    assert "versions=photo_versions or None" in loader
    assert "DELETE FROM {schema}.photo_thumbs" in loader


def test_ui_follows_motherduck_notebook_style() -> None:
    source = read("dives/what-the-duck/what-the-duck.tsx")

    for token in [
        "--md-cream-paper: #f4efea",
        "--md-charcoal-ink: #383838",
        "--md-sky-crayon: #6fc2ff",
        "--md-canary-banner: #ffde00",
        "--shadow-hard: -6px 6px 0 0 var(--md-charcoal-ink)",
        "font-family: var(--font-brand-mono)",
    ]:
        assert token in source

    assert "backdrop-filter" not in source
    assert "radial-gradient(" not in source
    assert "linear-gradient(" in source
    assert "font-size: clamp" not in source
    assert "letter-spacing: -" not in source


def test_semantic_search_index_includes_release_stage_embeddings() -> None:
    sql = read("sql/04_views.sql")

    assert "CREATE OR REPLACE VIEW what_the_duck.v_semantic_search_index" in sql
    assert "FROM what_the_duck.release_embedding_stages" in sql
    assert "embedding AS embedding_rich" in sql
    assert "NULL::VARCHAR AS version" in sql
    assert "NULL::VARCHAR AS codename" in sql
    assert "NULL::VARCHAR AS stage_name" in sql


def test_loader_persists_motherduck_embeddings_without_local_substitute() -> None:
    source = read("scripts/load_motherduck.py")

    assert "choices=('motherduck', 'skip')" in source
    assert "def persist_motherduck_embeddings" in source
    assert "embedding(embedded_text) AS embedding" in source
    assert "embedding(query_text) AS query_embedding" in source
    assert "def persist_umap_projection" in source
    assert "umap.UMAP" in source
    assert "metric='cosine'" in source
    assert "min_dist=0.28" in source
    assert "spread=1.7" in source
    assert "semantic_projection_metadata" in source
    assert "SET x_umap = p.x_umap" in source
    assert "embedding_health" in source
    assert "null_projection_rows" in source
    assert "persist_pca_projection" not in source
    assert "np.linalg.svd" not in source
    assert "persist_local_text_embeddings" not in source
    assert "TfidfVectorizer" not in source


def test_runbooks_use_uv_and_pnpm() -> None:
    readme = read("README.md")
    deploy_notes = read("docs/motherduck_deployment.md")
    makefile = read("Makefile")

    combined_docs = readme + deploy_notes
    assert "pnpm install" in readme
    assert "pnpm dev" in readme
    assert "uv run --no-project --with-requirements requirements.txt" in combined_docs
    assert " npm install" not in combined_docs
    assert " npm run" not in combined_docs
    assert "pip install" not in combined_docs

    assert "PNPM ?= pnpm" in makefile
    assert "UV_RUN ?= uv run --no-project --with-requirements requirements.txt" in makefile
    assert "\tnpm " not in makefile
    assert " npm " not in makefile


def test_submission_verifier_emits_temp_evidence_packet() -> None:
    verifier = read("scripts/verify_submission.py")
    rendered = read("scripts/verify_rendered_preview.py")
    makefile = read("Makefile")
    readme = read("README.md")
    packet = read("docs/most_creative_submission.md")

    assert "verify-submission" in makefile
    assert "scripts/verify_submission.py --database what_the_duck_db" in makefile
    assert "../temp/duckmaxxing-submission" in verifier
    assert "duckmaxxing-verification-" in verifier
    for check in ["Seed validation", "Static tests", "Preview build", "Rendered preview panels", "MotherDuck smoke"]:
        assert check in verifier
    assert "scripts/verify_rendered_preview.py" in verifier
    assert "duckmaxxing-rendered-preview-" in rendered
    for panel in ["Duck Migration Map", "Semantic Passport", "Semantic Migration Radar", "Under the Feathers of Duckmaxxing"]:
        assert panel in rendered
    assert "Security feathers" in rendered
    assert "No keyword routing, no custom fallback" in rendered
    assert "run_radar_probe" in verifier
    assert "array_cosine_similarity(q.query_embedding, s.embedding_rich)" in verifier
    assert "preset_query_embeddings" in verifier
    assert "v_semantic_search_index" in verifier
    assert "make verify-submission" in readme
    assert "make verify-submission" in packet


def test_most_creative_submission_packet_is_discoverable() -> None:
    readme = read("README.md")
    packet = read("docs/most_creative_submission.md")
    gallery = read("docs/gallery_submission_final.md")

    assert "docs/most_creative_submission.md" in readme
    assert "docs/gallery_submission_final.md" in readme
    assert "Divemaxxing Category 2, Most Creative" in packet
    assert "Divemaxxing Category 2: Most Creative" in gallery
    assert "https://app.motherduck.com/dives/823db4d1-48f2-4144-8008-37fdff4e7d8b" in packet
    assert "https://app.motherduck.com/dives/823db4d1-48f2-4144-8008-37fdff4e7d8b" in gallery
    assert "Verified live version:** 23" in packet
    assert "Verified live version: `23`" in gallery
    assert "Wildest Migration Postcards" in packet
    assert "Wildest Migration Postcards" in gallery
    assert "route distance" in packet
    assert "Semantic Customs Interview" in packet
    assert "Semantic Customs Interview" in gallery
    assert "Semantic Migration Radar" in packet
    assert "Semantic Migration Radar" in gallery
    assert "Judge’s Field Card" in packet
    assert "duckmaxxing-verification-20260617T225722Z.md" in gallery
    assert "duckmaxxing-rendered-preview-20260617T225722Z.png" in gallery
    for criterion in ["Originality", "Ambition", "Execution"]:
        assert f"### {criterion}" in packet
        assert f"**{criterion}:**" in gallery
    for receipt in ["release codenames", "embedding stamps", "GBIF occurrence points", "UMAP projected rows"]:
        assert receipt in packet
