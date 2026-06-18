from pathlib import Path


DIVE = Path(__file__).resolve().parents[1] / "dive" / "DuckWorthDive.jsx"


def test_dive_preserves_core_interactions():
    source = DIVE.read_text(encoding="utf-8")
    for expected in [
        "useDiveState",
        "useState",
        'import * as d3 from "d3";',
        "setSelectedPresetId",
        "setSearchText",
        "setThreshold",
        "setSelectedProductId",
        "semantic_product_search",
        "semantic_shelf_kpis",
        "semantic_shelf_trend",
        "semantic_family_mix",
    ]:
        assert expected in source
    for removed in [
        "setRegion",
        "setChannel",
        "threshold_sensitivity",
        "keyword_vs_semantic",
        "function ThresholdSensitivity",
        "function ComparisonCard",
        "dw-filter-row",
    ]:
        assert removed not in source
    assert "dw-pill-reset" in source
    assert "Reset</button>" in source
    assert "randomPreset" in source
    assert "choosePreset" in source
    assert "dw-dice-button" in source
    assert "Pick a random preset search" in source
    assert "readOnly" in source
    assert "public-mode" in source
    assert "aria-busy={loading}" in source
    assert "Public gallery mode:" in source
    assert "text search is locked here" in source
    assert "internal MotherDuck deployment" in source
    assert "Shelf width" in source
    assert "minimum likeness" in source
    assert 'min="0"' in source
    assert 'max="1"' in source
    assert 'useDiveState("thresholdPreset", "preset_default")' in source
    assert "thresholdPresetId === activePreset.id" in source
    assert "clamp(savedThreshold, 0, 1)" in source
    assert "dw-shelf-summary" in source
    assert "Included rows drive worth" in source
    assert "Revenue anchor" in source
    assert "Select to sync the lake note" in source
    assert "onSubmit={(event) =>" not in source
    assert "Apply search" not in source
    assert "setSearchText(e.target.value)" not in source
    assert "setDraftSearchText(e.target.value)" not in source
    assert "handleKeyboardSelect" in source
    assert 'aria-pressed={active}' in source
    assert 'tabIndex={keyboardFocusable ? "0" : "-1"}' in source
    assert 'role={keyboardFocusable ? "button" : undefined}' in source
    assert 'aria-label={keyboardFocusable ? `${p.product_name}, ${statusText(status)}, fit ${sim(p.similarity)}, revenue ${money(p.revenue)}` : undefined}' in source
    assert 'role="group" aria-label="Semantic Lake product map with selectable product points"' in source


def test_dive_uses_shareable_state_and_quoted_database_qualifier():
    source = DIVE.read_text(encoding="utf-8")
    assert 'import { useSQLQuery, useDiveState } from "@motherduck/react-sql-query";' in source
    assert 'export const REQUIRED_DATABASES = [' in source
    assert 'type: "share"' in source
    assert 'path: "md:_share/duckworth/' in source
    assert 'alias: "duckworth"' in source
    assert 'FROM "duckworth"."main".semantic_product_search' in source
    assert "${DB}" not in source
    assert 'const [selectedPresetId, setSelectedPresetId] = useDiveState("preset", "baby_bath");' in source
    assert "data?.rows" not in source


def test_dive_leads_with_visualization_and_moves_technical_details_downpage():
    source = DIVE.read_text(encoding="utf-8")
    assert "function StoryRail" in source
    assert "function Takeaway" in source
    assert "function SemanticLake" in source
    assert "Semantic Lake" in source
    assert "Semantic shelf terrain" not in source
    assert "Which products match this search, and what are they worth?" in source
    assert "Synthetic duck sales data on MotherDuck." in source
    assert "Pick a search, read its worth, inspect the lake, choose the lead." not in source
    assert "What matters:" in source
    assert "This search finds" in source
    assert "average likeness" in source
    assert "Lead with ${topFamily}" in source
    assert 'edge.reduce((sum, row) => sum + asNumber(row.revenue), 0)' in source
    assert "<b>Top match:</b>" in source
    assert "<b>At edge:</b>" in source
    assert "<b>Edge value:</b>" in source
    assert "1 Search" in source
    assert "Recommendation engine powered by Semantic Search." in source
    assert "see product drivers" in source
    assert "minimum likeness" in source
    assert "broader shelf: more products, looser likeness" in source
    assert "tighter shelf: fewer products, closer likeness" in source
    assert "Jan 2025-May 2026 synthetic sales" not in source
    assert "2 Worth" in source
    assert "3 Semantic Lake" in source
    assert "4 Shelf" in source
    assert 'className="dw-command-grid"' in source
    assert 'className="dw-worth-stack"' in source
    assert "Map position is orientation only. Click points, or use the shelf table for the full keyboard view." not in source
    assert 'aria-label="Shelf width minimum likeness"' in source
    assert "<b>Minimum likeness:</b>" in source
    assert "Try broadening shelf width or choosing a preset chip." in source
    for expected in ["Products", "Revenue", "Margin", "Margin rate", "Units sold", "Avg likeness"]:
        assert f'label: "{expected}"' in source
    assert "dw-kpi-hint" not in source
    assert "function MerchandisingCall" in source
    assert "Merchandising call" in source
    assert "use ${topFamily} as demand evidence" in source
    assert "with ${money(edgeRevenue)} waiting at the edge" in source
    assert "${money(selectedProduct.revenue)} revenue" in source
    assert "Custom search needs MotherDuck embedding()" not in source
    assert "setSelectedProductId(null)" in source
    assert 'WHERE product_id = ${sqlString(selectedProduct?.product_id || "__none__")}' in source
    assert "Next review" in source
    assert "pond-ripple" not in source
    assert "pond-shoreline" in source
    assert "The map shows which products drive the worth answer." not in source
    assert "<p>{searchText}</p>" not in source
    assert "const lakeCounts = useMemo(() => ({" in source
    assert 'rows.filter((r) => r.shelf_status === "included").length' in source
    assert 'aria-label="Semantic Lake shelf counts"' in source
    assert "dw-lake-stats" in source
    assert "dw-lake-selected" not in source
    assert "function DetailDrawer" not in source
    assert "<DetailDrawer" not in source
    assert "focused product" not in source.lower()
    assert "selected product panel" not in source.lower()
    assert source.index("<StoryRail") < source.index("<Controls")
    assert source.index("<Controls") < source.index("<KPIBar")
    assert source.index("<KPIBar") < source.index("<Takeaway")
    assert source.index("<Takeaway") < source.index("<SemanticLake")
    assert source.index("<KPIBar") < source.index("<SemanticLake")
    assert source.index("{hasError && (") < source.index("<SemanticLake")
    assert source.index("<SemanticLake") < source.index("<ProductShelfTable")
    assert source.index("<CategoryMix") < source.index("<MerchandisingCall")
    assert source.index("<MerchandisingCall") < source.index("<TechnicalNotes")
    assert source.index("<TechnicalNotes") > source.index("<ProductShelfTable")
    assert "How DuckWorth Works" in source
    assert "Recommendation engine powered by semantic search." in source
    assert "Turn text into meaning" in source
    assert "Find what the shopper meant" in source
    assert "even when the search skips exact product words or spelling" in source
    assert "Spread Semantic Lake" in source
    assert "runs UMAP with cosine distance and spread-out settings" in source
    assert "text-transform: none;" in source
    assert "Tiny duck, actual utility.</span>" in source
    assert ".dw-footer span { display: block; }" in source
    tech_source = source[source.index("function TechnicalNotes"):source.index("export default function Dive")]
    assert "MotherDuck `embedding()`" in tech_source
    assert "`array_cosine_similarity()` ranks products by meaning" in tech_source
    hero_start = source.index("function Hero")
    controls_start = source.index("function Controls")
    hero_source = source[hero_start:controls_start]
    assert "embedding()" not in hero_source
    assert "array_cosine_similarity()" not in hero_source
    controls_source = source[controls_start:source.index("function KPIBar")]
    assert "internal MotherDuck deployment" in controls_source
    assert "embedding()" in controls_source
    assert "array_cosine_similarity()" not in controls_source


def test_dive_embeds_playful_png_duck_figures_as_decoration():
    source = DIVE.read_text(encoding="utf-8")
    assert "const DUCK_PNGS" in source
    assert source.count("data:image/png;base64,") >= 4
    assert "function DuckDecor" in source
    assert "function DuckFigure" in source
    assert ".dw-duck-decor .dw-duck-figure" in source
    assert "opacity: .72" in source
    assert "opacity: .58" in source
    assert 'alt=""' in source
    assert 'aria-hidden="true"' in source
    for expected in [
        "duck-captain",
        "duck-sparkle",
        "duck-float",
        "duck-sleepy",
        "duck-hero",
        "duck-lake-corner",
    ]:
        assert expected in source


def test_dive_follows_ui_md_notebook_visual_system():
    source = DIVE.read_text(encoding="utf-8")
    for expected in [
        "--md-cream-paper: #f4efea",
        "--md-charcoal-ink: #383838",
        "--md-graphite: #696969",
        "--md-sky-crayon: #6fc2ff",
        "--md-canary-banner: #ffde00",
        "--md-duck-bill-orange: #ff9538",
        "--radius-sm: 2px",
        "--border-ink: 2px solid var(--md-charcoal-ink)",
        "--shadow-hard: -6px 6px 0 0 var(--md-charcoal-ink)",
        "font-family: var(--font-brand-mono)",
        "letter-spacing: 0",
        ".dw-shell, .dw-shell *, .dw-shell *::before, .dw-shell *::after { box-sizing: border-box; }",
        ".dw-section-stamp",
        ".dw-command-grid",
        ".dw-worth-stack",
        ".dw-judge-cue",
        "flex-wrap: nowrap",
        ".dw-pill-reset { min-height: 24px",
    ]:
        assert expected in source
    for forbidden in [
        "backdrop-filter",
        "blur(",
        "box-shadow: 0 18px",
        "box-shadow: 0 12px",
        "border-radius: 8px",
        "linear-gradient(",
        "radial-gradient(",
    ]:
        assert forbidden not in source


def test_dive_css_avoids_known_visual_rough_edges():
    source = DIVE.read_text(encoding="utf-8")
    assert "letter-spacing: -" not in source
    assert "letter-spacing: 0.02em" not in source
    assert "font-size: clamp" not in source
    assert "8vw" not in source
    assert "border-radius: 30px" not in source
    assert "border-radius: 26px" not in source


def test_semantic_lake_is_decluttered_but_still_data_driven():
    source = DIVE.read_text(encoding="utf-8")
    lake_source = source[source.index("function SemanticLake"):source.index("function SalesTrend")]
    assert "d3.extent" in lake_source
    assert "d3.scaleLinear" in lake_source
    assert "d3.scaleSqrt" in lake_source
    assert "d3.forceSimulation" in lake_source
    assert "d3.forceCollide" in lake_source
    assert "function labelMetrics" in source
    assert "String(text).length * 6.3" in source
    assert "d.radius + 13" in lake_source
    assert "labelCenterX" in lake_source
    assert "labelAnchor === \"start\" ? labelX - 7 : labelX + 7" in lake_source
    assert "x_semantic" in lake_source
    assert "y_semantic" in lake_source
    assert "embedding(" not in lake_source
    assert "PCA" not in lake_source
    assert 'filter((r) => r.shelf_status === "included").slice(0, 72)' in source
    assert 'filter((r) => r.shelf_status === "borderline").slice(0, 30)' in source
    assert 'filter((r) => r.shelf_status === "nearby").slice(0, 18)' in source
    assert ".slice(0, 3)" in lake_source
    assert "[0, 1, 2].map((ring)" not in source
    assert "usable.slice(0, 240)" not in source
    assert "softGlow" not in source
    assert "feGaussianBlur" not in source
    assert "lake-axis" not in source
    assert "lake-label-line" in source
    assert "lake-top-duck" in source
    assert "circle size = revenue" in source
    assert "higher revenue" in source
    assert "lake-size-legend" in source
    assert "dw-lake-stats" in source
    assert 'aria-label="Semantic Lake shelf counts" aria-live="polite"' in source
    assert "const [hoveredProductId, setHoveredProductId] = useState(null)" in lake_source
    assert "const explicitSelectedPoint = selectedProductId ? selectedPoint : null" in lake_source
    assert "const tooltipPoint = hoveredPoint || explicitSelectedPoint" in lake_source
    assert "lake-tooltip" in source
    assert "lake-tooltip-leader" in source
    assert "<title>{`${p.product_name}" not in lake_source
    assert ".map-point.borderline { fill: var(--md-duck-bill-orange); opacity: .74; stroke-width: 1.7; stroke-dasharray: 4 2; }" in source
    assert ".map-point.nearby { fill: var(--md-sky-crayon); opacity: .38; stroke-width: 1.3; stroke-dasharray: 1 3; }" in source
    assert ".legend.borderline { background: var(--md-duck-bill-orange); border: 2px dashed var(--md-charcoal-ink); }" in source
    assert ".legend.nearby { background: transparent; border: 2px dotted var(--md-charcoal-ink); box-shadow: inset 0 0 0 3px var(--md-sky-crayon); }" in source
    assert "keyboardProductIds" in source
    assert 'sort((a, b) => asNumber(b.similarity) - asNumber(a.similarity))' in source
    for expected in ["in shelf: clears cutoff", "edge: almost fits", "near miss: context"]:
        assert expected in lake_source


def test_product_shelf_summary_is_live_and_not_a_side_panel():
    source = DIVE.read_text(encoding="utf-8")
    assert 'aria-label="Product shelf summary" aria-live="polite"' in source
    assert "<ProductShelfTable" in source
    assert "<DetailDrawer" not in source
    assert "dw-selected-product" not in source
    assert "statusText(r.shelf_status)" in source
    assert 'data-label="Product"' in source
    assert 'data-label="Fit"' in source
    assert "content: attr(data-label)" in source
    assert ".dw-table thead {" in source
    assert ".dw-table thead tr, .dw-table thead th {" in source
    assert ".dw-table tbody, .dw-table tr, .dw-table td { display: block; width: 100%; }" in source
    assert ".dw-table th:nth-child(2)" not in source
    assert 'className="dw-row-select"' in source
    assert 'aria-pressed={selectedProductId === r.product_id}' in source
    table_source = source[source.index("function ProductShelfTable"):source.index("function TechnicalNotes")]
    assert 'role="button"' not in table_source
    assert 'tabIndex="0"' not in table_source


def test_below_fold_charts_have_accessible_summaries():
    source = DIVE.read_text(encoding="utf-8")
    assert 'role="img" aria-label="Monthly revenue trend for the current semantic shelf"' in source
    assert "Line chart of monthly revenue for products currently included by the selected search and shelf width." in source
    assert 'role="list" aria-label={`Revenue by product family for the current semantic shelf. ${summary}`}' in source
    assert 'role="listitem"' in source
    assert "selectedTrendSql" in source
    assert '"duckworth"."main".monthly_product_sales' in source
    assert "selected product" in source
    assert "line secondary" in source
    assert "yTicks" in source
    assert "Peak shelf month" in source
    assert "{money(tick.value)}" in source
    assert ".dw-chart-callout" in source


def test_merchandising_call_turns_exploration_into_a_decision():
    source = DIVE.read_text(encoding="utf-8")
    call_source = source[source.index("function MerchandisingCall"):source.index("function ProductShelfTable")]
    assert 'aria-live="polite"' in call_source
    assert "searchText" in call_source
    assert "threshold" in call_source
    assert "shortSearchLabel(searchText)" in call_source
    assert "shelfContext(rows).topFamily" in call_source
    assert "edge.reduce((sum, row) => sum + asNumber(row.revenue), 0)" in call_source
    assert "selectedProduct" in call_source
    for expected in ["Lead with", "Worth", "Signal", "Next review"]:
        assert expected in call_source
    assert "Waiting for shelf rows before making the call." in call_source
    assert "The decision updates after MotherDuck returns the current semantic shelf." in call_source


def test_takeaway_makes_interaction_effect_visible_without_old_panels():
    source = DIVE.read_text(encoding="utf-8")
    takeaway_source = source[source.index("function Takeaway"):source.index("function EmptyState")]
    assert 'rows.filter((r) => r.shelf_status === "borderline")' in takeaway_source
    assert "edge.reduce((sum, row) => sum + asNumber(row.revenue), 0)" in takeaway_source
    assert "Calculating this search against the live product shelf." in takeaway_source
    assert "<th>Fit</th>" in source
    for expected in ["Top match", "Family", "At edge", "Edge value", "Minimum likeness"]:
        assert expected in takeaway_source
    assert "function ShelfDynamics" not in source
    assert ".dw-dynamics" not in source
    assert "threshold_sensitivity" not in source
    assert "function ThresholdSensitivity" not in source
