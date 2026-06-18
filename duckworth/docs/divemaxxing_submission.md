# DuckWorth DiveMaxxing Submission Packet

## Entry

**Title:** DuckWorth

**Short description:** A semantic sales lens powered by MotherDuck: find products by meaning, measure what they are worth.

**Category positioning:** Best Overall.

**Live Dive URL:** https://app.motherduck.com/dives/51ab3fec-8cfd-43b1-8ff3-0b6612305ee6

**Current live version:** 69, updated June 17, 2026 at 11:45 PM ET.

**Required database resource:** `md:_share/duckworth/ad1289be-41fa-4c9f-84ef-0c9d3ec6ba68` aliased as `duckworth`.

## Why It Fits Best Overall

DuckWorth tells a guided data story: a merchandiser starts with a search, reads what that semantic shelf is worth and which family leads it, uses a D3-assisted Semantic Lake to see the products behind the answer, inspects the shelf, and ends with a merchandising call.

The strongest judging angle is clarity plus earned interactivity. The story rail frames `Search -> Worth -> Semantic Lake -> Shelf`; preset chips make the story legible in seconds; the dice button jumps to another preset search; shelf-width movement, lake selection, and product-table selection let judges explore without losing the thread.

The semantic contract is real and familiar: like a shopping-site recommendation system, DuckWorth finds products by what the shopper seems to mean, not by exact spelling or exact product words. Product and preset-query embeddings are persisted dense MotherDuck `embedding()` vectors, public-gallery text entry is locked because shared Dives cannot rely on account-specific live embedding, search ranking uses raw `array_cosine_similarity()`, and the lake reads persisted UMAP coordinates computed from L2-normalized product embeddings. In an internal MotherDuck deployment, the same disabled box can become live text search with `embedding()` seamlessly. D3 is used only for SVG scaling, revenue radius mapping, and deterministic label collision over top-match labels plus the duck annotation.

The final screen is deliberately judge-facing: the first viewport asks the question verbatim, shows the story rail, lets judges choose a search, summarizes the worth answer, and then leads into Semantic Lake. The shelf-width control spans 0 to 1 and opens each preset at its tuned default, while broader shelves invite more products with looser likeness and tighter shelves keep fewer, closer matches. The lake names shelf counts directly, and the Product Shelf summary explains what to inspect next without opening a separate detail panel. The hero and final call both point toward the same action: decide what to lead with.

## Best Overall Scorecard

**Narrative:** The Dive answers one plain question: *what is this search worth?* The first screen gives judges the path up front: `1 Search`, `2 Worth`, `3 Semantic Lake`, `4 Shelf`. The experience moves from preset search to sales answer to meaning map to product inspection.

**Design:** The visual system keeps a playful cream-paper, hard-border, duck-notebook style without turning the analytic surface into a corporate dashboard. Semantic Lake is the memory hook: a pond-like map with compact labels, a duck marker for the top match, status patterns that do not rely on color alone, and a circle-size legend for sales weight.

**Interactivity:** Every control earns its place. Preset chips provide fast story starts, the dice button randomizes the search, the public text box honestly stays read-only, the shelf-width slider changes product inclusion, and clicking either a lake point or a shelf row syncs the lake note, selected-product trend overlay, and final merchandising call.

**Clarity:** The yellow `What matters` strip states the live takeaway and recommended call in business language, then gives compact top-match, family, edge, and likeness context without crowding the first viewport. The final `Merchandising call` panel answers "what should I do with this shelf?" before the technical notes explain the MotherDuck mechanics.

## Gallery-Ready Copy

**Suggested long description:** DuckWorth answers a retail question: what is this search worth? Like a shopping recommendation engine, it uses real MotherDuck embeddings and raw cosine similarity to find products by meaning rather than exact spelling, visualizes that shelf as Semantic Lake, rolls the result into revenue, margin, trend, mix, and product detail views, then closes with a merchandising decision.

**Judge demo path:** Start with the Baby bath gifts preset, point to the yellow worth takeaway, then open Semantic Lake. Move the shelf-width slider to show the trade-off between tighter semantic fit and broader sales value, switch to Office or Peking duck, click a lake point or product row, scroll to Sales trend to see the selected product overlaid against the whole shelf, and close on the Merchandising call.

## Verification Checklist

- [x] `uv run --no-project --with-requirements requirements.txt python scripts/validate_synthetic_data.py`
- [x] `uv run --no-project --with-requirements requirements.txt --with pytest python -m pytest tests -q`
- [x] `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode motherduck --create-dive`
- [x] `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --embedding-mode existing --create-dive`
- [x] `uv run --no-project --with-requirements requirements.txt python scripts/load_to_motherduck.py --smoke-only`
- [x] `dive/dive_metadata.json` contains a non-empty `id` and `url`.
- [x] Live Dive v69 uses the share-backed required database resource above.
- [x] Sampled product embeddings are dense real vectors: 512 dimensions and 0 exact zero entries in the MotherDuck MCP check.
- [x] Share-backed validation reports products=404, presets=8, projection=404, and UMAP metadata on the live semantic projection table.
- [x] Smoke output reports `projection: method=umap, metric=l2_normalized_umap_cosine`.
- [x] Public preset defaults use real-cosine tuned minimum likeness values so each search opens with roughly 15-20 included products.
- [x] Share verification shows dense product/query embeddings with 0 exact-zero entries in sampled vectors.
- [x] MotherDuck MCP lists the `duckworth` database and confirms the semantic embedding/projection tables are present.
- [x] Preset state URL updates the search and KPI values.
- [x] Public text box is read-only with a dice button for random preset searches and an obvious internal-MotherDuck `embedding()` note.
- [x] Technical notes explain embedding similarity as a shopping-site recommendation system that finds intended products without exact product words or spelling.
- [x] Minimum-likeness shelf width changes product counts and revenue in smoke checks.
- [x] Semantic Lake uses D3-assisted scales, point radii, and label collision while reading persisted `x_semantic` / `y_semantic`.
- [x] Semantic Lake label collision reserves room for top-product labels, the duck annotation, and the circle-size legend.
- [x] Semantic Lake uses a styled in-map tooltip for hover/focus/selection and removes the old dashed ripple rings.
- [x] Semantic Lake uses dashed/dotted status marks in addition to color for edge and near-miss products.
- [x] Semantic Lake keeps every point clickable while exposing only labeled/selected points as keyboard buttons; the Product Shelf remains the full keyboard-friendly list.
- [x] Product Shelf includes a compact live summary, mobile card-style rows, and no separate selected-product side panel.
- [x] Takeaway states the recommended call and lead family, while facts show current top match, family, edge count, edge value, and shelf width without adding a separate panel.
- [x] Clicking a lake point or shelf row overlays the selected product on the Sales trend chart.
- [x] Merchandising call turns shelf worth, margin, edge value, and selected-product inspection into an explicit decision.
- [x] Trend and family-mix charts include accessible summaries for screen-reader users; Sales Trend also shows dollar y-axis labels and a peak-month callout.
- [x] KPI hint text uses plain analytic language while the surrounding visual system stays playful.
- [x] Local rendered desktop preview shows no framework overlay, query modal, sideways overflow, clipped core controls, or Semantic Lake label overlap.
- [x] Local rendered mobile preview shows no sideways overflow and renders Product Shelf as labeled card-style rows.

Internal verification caveats are tracked in `docs/acceptance_checklist.md`; this packet is the judge-facing submission copy.

## Manual Gallery Submission Notes

The DiveMaxxing official rules list the submission period as May 27, 2026 at 12:00 AM PT through June 22, 2026 at 11:59 PM PT. Submit only after the live URL and checks above are complete.

Manual steps:

1. Open the live Dive URL from `dive/dive_metadata.json`.
2. Confirm the final title is **DuckWorth**.
3. Use the short description above.
4. Select the contest/gallery entry option in MotherDuck.
5. Choose Best Overall positioning where the form asks for category or framing.
6. Save or submit in the MotherDuck gallery UI.

Do not submit from automation without explicit user approval.
