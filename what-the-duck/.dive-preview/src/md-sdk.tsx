import { useEffect, useState } from "react";
import { countrySummary, mapPoints, releaseCards, releaseEmbeddingStages, semanticEntities } from "./mockData";
import basemapGeoJSONText from "../../data/basemaps/ne_110m_land.geojson?raw";
import conservationStatusCSV from "../../data/seed/species_conservation_status.csv?raw";
import speciesFunFactsCSV from "../../data/seed/species_fun_facts.csv?raw";

type QueryState<T> = { data: T[]; isLoading: boolean; error: Error | null };

function normalize(s: string): string {
  return s.toLowerCase().replace(/[^a-z0-9\s]+/g, " ").replace(/\s+/g, " ").trim();
}

function scoreText(query: string, text: string): number {
  const q = normalize(query).split(" ").filter(Boolean);
  const hay = normalize(text);
  if (!q.length) return 0.5;
  let score = 0;
  for (const term of q) {
    if (hay.includes(term)) score += 1;
  }
  // A few semantic-ish nudges so the mock behaves less like a brick.
  if (/lakehouse|snapshot|table format/.test(query.toLowerCase()) && /ducklake|parquet|iceberg|lakehouse|snapshot/.test(hay)) score += 2.5;
  if (/encryption|merge|iceberg/.test(query.toLowerCase()) && /andium|encryption|merge|iceberg/.test(hay)) score += 2.5;
  if (/new zealand|paradise/.test(query.toLowerCase()) && /variegata|new zealand|paradise/.test(hay)) score += 2.5;
  if (/emoji|delimiter|1f986|hash|byte/.test(query.toLowerCase()) && /emoji|delimiter|1f986|byte|hash/.test(hay)) score += 2.5;
  if (/peking|cuisine|food|pancake/.test(query.toLowerCase()) && /peking|cuisine|roasted|food/.test(hay)) score += 2.5;
  if (/quack|protocol|server|http/.test(query.toLowerCase()) && /quack|protocol|server|http/.test(hay)) score += 2.5;
  return score / Math.max(1, q.length);
}

function extractSingleQuoted(sql: string): string {
  const m = sql.match(/embedding\('((?:''|[^'])*)'\)/i);
  return m ? m[1].replace(/''/g, "'") : "";
}

function extractVersion(sql: string): string | null {
  const m = sql.match(/version\s*=\s*'([^']+)'/i);
  return m ? m[1] : null;
}

function extractPresetId(sql: string): string | null {
  const m = sql.match(/preset_id\s*=\s*'([^']+)'/i);
  return m ? m[1] : null;
}

function extractScientificName(sql: string): string | null {
  const m = sql.match(/scientific_name\s*=\s*'([^']+)'/i);
  return m ? m[1].replace(/''/g, "'") : null;
}

function parseCSVRows(csv: string): Record<string, string>[] {
  const lines = csv.trim().split(/\r?\n/);
  const headers = lines.length ? parseCSVLine(lines.shift() || "") : [];
  return lines.filter(Boolean).map((line) => {
    const values = parseCSVLine(line);
    return Object.fromEntries(headers.map((header, idx) => [header, values[idx] || ""]));
  });
}

function parseCSVLine(line: string): string[] {
  const values: string[] = [];
  let current = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i += 1) {
    const char = line[i];
    const next = line[i + 1];
    if (char === '"' && inQuotes && next === '"') {
      current += '"';
      i += 1;
    } else if (char === '"') {
      inQuotes = !inQuotes;
    } else if (char === "," && !inQuotes) {
      values.push(current);
      current = "";
    } else {
      current += char;
    }
  }
  values.push(current);
  return values;
}

const conservationStatusByScientificName = new Map(
  parseCSVRows(conservationStatusCSV).map((row) => [row.scientific_name, row])
);

const funFactByScientificName = new Map(
  parseCSVRows(speciesFunFactsCSV).map((row) => [row.scientific_name, row])
);

const STAGE_LABELS: Record<string, string> = {
  name_only: "Codename",
  scientific_name: "Scientific name",
  bird_context: "Wild Duck",
  release_context: "DuckDB version",
  feature_context: "Release note",
};

function displayStageLabel(stageName: string): string {
  return STAGE_LABELS[stageName] || stageName;
}

const semanticQueryPresets = [
  {
    preset_id: "lakehouse",
    label: "Lakehouse snapshots",
    query_text: "DuckDB releases about lakehouse tables, snapshots, Iceberg, Delta, DuckLake, Parquet, metadata, and external file workflows.",
    display_order: 10,
  },
  {
    preset_id: "security",
    label: "Security feathers",
    query_text: "DuckDB releases about encryption, secrets, credentials, access control, secure storage, and production stability.",
    display_order: 20,
  },
  {
    preset_id: "geo",
    label: "Map ducks",
    query_text: "DuckDB releases about spatial data, geometry, geospatial joins, maps, regions, bird ranges, and occurrence points.",
    display_order: 30,
  },
  {
    preset_id: "cli",
    label: "Friendly CLI",
    query_text: "DuckDB releases about command line ergonomics, friendly SQL, prompts, direct file queries, shell workflows, and developer experience.",
    display_order: 40,
  },
  {
    preset_id: "weird",
    label: "Delightfully weird",
    query_text: "DuckDB release lore involving emoji delimiters, fictional ducks, extinct taxa, easter eggs, food decoys, and strange protocol birds.",
    display_order: 50,
  },
];

function previewDuckPhotoDataURL(name: string): string {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360">
    <rect width="640" height="360" fill="#ebf9ff"/>
    <path d="M0 278 C150 250 258 296 420 270 C514 254 574 268 640 246 L640 360 L0 360 Z" fill="#38c1b0" opacity=".35"/>
    <circle cx="390" cy="112" r="54" fill="#ffde00" stroke="#383838" stroke-width="10"/>
    <ellipse cx="284" cy="198" rx="148" ry="83" fill="#ffffff" stroke="#383838" stroke-width="10"/>
    <path d="M435 116 L510 96 L464 142 Z" fill="#ff9538" stroke="#383838" stroke-width="10"/>
    <circle cx="407" cy="101" r="8" fill="#383838"/>
    <text x="38" y="52" font-family="monospace" font-size="28" font-weight="700" fill="#383838">${name}</text>
  </svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

function releaseRows() {
  return releaseCards.map((r: any) => ({
    ...r,
    is_patch: r.is_patch === true || r.is_patch === "True" || r.is_patch === "true",
    is_lts: r.is_lts === true || r.is_lts === "True" || r.is_lts === "true",
    is_fictional: r.is_fictional === true || r.is_fictional === "True" || r.is_fictional === "true",
    is_extinct: r.is_extinct === true || r.is_extinct === "True" || r.is_extinct === "true",
    conservation_status_code: conservationStatusByScientificName.get(r.scientific_name)?.status_code || "",
    conservation_status_label: conservationStatusByScientificName.get(r.scientific_name)?.status_label || "",
    conservation_status_authority: conservationStatusByScientificName.get(r.scientific_name)?.status_authority || "",
    conservation_source_url: conservationStatusByScientificName.get(r.scientific_name)?.source_url || "",
    conservation_source_citation: conservationStatusByScientificName.get(r.scientific_name)?.source_citation || "",
    conservation_accessed_on: conservationStatusByScientificName.get(r.scientific_name)?.accessed_on || "",
    fun_fact_text: funFactByScientificName.get(r.scientific_name)?.fact_text || "",
    fun_fact_source_label: funFactByScientificName.get(r.scientific_name)?.source_label || "",
    fun_fact_source_url: funFactByScientificName.get(r.scientific_name)?.source_url || "",
    primary_feature_tags: r.feature_tags_text?.split("|").sort().join(", ") || ""
  })).sort((a: any, b: any) => String(b.release_date).localeCompare(String(a.release_date)));
}

function semanticMapRows() {
  const stageRows = releaseEmbeddingStages.map((s: any) => ({
    entity_id: `stage:${s.version}:${s.stage_name}`,
    label: `${s.codename} · ${displayStageLabel(s.stage_name)}`,
    entity_class: "release_stage",
    semantic_zone: displayStageLabel(s.stage_name),
    short_context: s.embedded_text,
    rich_context: s.embedded_text,
    source_label: "DuckDB release stage",
    x_umap: Number(s.x_umap),
    y_umap: Number(s.y_umap),
    display_size: s.stage_name === "feature_context" ? 11 : 8,
    version: s.version,
    codename: s.codename,
    stage_order: Number(s.stage_order),
    stage_name: s.stage_name
  }));
  const entityRows = semanticEntities.map((e: any) => ({
    ...e,
    x_umap: Number(e.x_umap),
    y_umap: Number(e.y_umap),
    display_size: Number(e.display_size || 8)
  }));
  return [...stageRows, ...entityRows];
}

function migrationPostcardRows() {
  const releaseByVersion = new Map(releaseRows().map((release: any) => [release.version, release]));
  const grouped = releaseEmbeddingStages.reduce((acc: Record<string, any[]>, stage: any) => {
    acc[stage.version] = acc[stage.version] || [];
    acc[stage.version].push(stage);
    return acc;
  }, {});
  return Object.entries(grouped)
    .map(([version, rawStages]) => {
      const stages = rawStages.sort((a: any, b: any) => Number(a.stage_order) - Number(b.stage_order));
      const route_distance = stages.slice(1).reduce((sum: number, stage: any, idx: number) => {
        const prev = stages[idx];
        return sum + Math.hypot(Number(stage.x_umap) - Number(prev.x_umap), Number(stage.y_umap) - Number(prev.y_umap));
      }, 0);
      const release: any = releaseByVersion.get(version) || {};
      return {
        version,
        codename: release.codename || stages[0]?.codename || "",
        common_name: release.common_name || "",
        scientific_name: release.scientific_name || "",
        route_distance,
        departure_stage: "Codename",
        arrival_stage: "Release note",
        feature_summary: release.feature_summary || "",
      };
    })
    .sort((a: any, b: any) => b.route_distance - a.route_distance)
    .slice(0, 6);
}

function semanticRadarRows(presetId: string | null) {
  const preset = semanticQueryPresets.find((item) => item.preset_id === presetId) || semanticQueryPresets[0];
  return semanticMapRows()
    .map((row: any) => ({
      ...row,
      similarity: scoreText(preset.query_text, `${row.label} ${row.semantic_zone} ${row.short_context} ${row.rich_context || ""}`),
    }))
    .sort((a: any, b: any) => b.similarity - a.similarity)
    .slice(0, 8);
}

function driftDecoderRows(version: string | null) {
  const stages = releaseEmbeddingStages
    .filter((stage: any) => !version || stage.version === version)
    .sort((a: any, b: any) => Number(a.stage_order) - Number(b.stage_order));
  const hops = stages.slice(1).map((stage: any, idx: number) => {
    const prev = stages[idx];
    return {
      version: stage.version,
      codename: stage.codename,
      from_stage: prev.stage_name,
      to_stage: stage.stage_name,
      hop_distance: Math.hypot(Number(stage.x_umap) - Number(prev.x_umap), Number(stage.y_umap) - Number(prev.y_umap)),
      from_text: prev.embedded_text,
      to_text: stage.embedded_text,
    };
  });
  return hops.sort((a: any, b: any) => b.hop_distance - a.hop_distance).slice(0, 1);
}

function runMockQuery(sql: string): any[] {
  const lower = sql.toLowerCase();
  if (lower.includes("v_release_cards")) return releaseRows();

  if (lower.includes("semantic_query_presets")) return semanticQueryPresets;

  if (lower.includes("preset_query_embeddings") && lower.includes("v_semantic_search_index")) {
    return semanticRadarRows(extractPresetId(sql));
  }

  if (lower.includes("hop_distance") && lower.includes("from_stage") && lower.includes("release_embedding_stages")) {
    return driftDecoderRows(extractVersion(sql));
  }

  if (lower.includes("route_distance") && lower.includes("release_embedding_stages") && lower.includes("duckdb_releases")) {
    return migrationPostcardRows();
  }

  if (lower.includes("release_embedding_stages")) {
    const version = extractVersion(sql);
    return releaseEmbeddingStages
      .filter((s: any) => !version || s.version === version)
      .map((s: any) => ({ ...s, stage_order: Number(s.stage_order), x_umap: Number(s.x_umap), y_umap: Number(s.y_umap) }))
      .sort((a: any, b: any) => a.stage_order - b.stage_order);
  }

  if (lower.includes("v_map_points")) {
    const version = extractVersion(sql);
    return mapPoints
      .filter((p: any) => !version || p.version === version)
      .map((p: any) => ({ ...p, lat: Number(p.lat), lon: Number(p.lon), n_records: Number(p.n_records) }))
      .sort((a: any, b: any) => b.n_records - a.n_records);
  }

  if (lower.includes("species_country_summary")) {
    const version = extractVersion(sql);
    return countrySummary
      .filter((p: any) => !version || p.version === version)
      .map((p: any) => ({ ...p, occurrence_count: Number(p.occurrence_count || 0) }))
      .sort((a: any, b: any) => b.occurrence_count - a.occurrence_count);
  }

  if (lower.includes("v_semantic_map")) return semanticMapRows();

  if (lower.includes("basemap_geojson")) {
    return [{
      name: "ne_110m_land",
      source: "Natural Earth 1:110m land, public domain",
      geojson: basemapGeoJSONText,
    }];
  }

  if (lower.includes("photo_thumbs")) {
    const scientificName = extractScientificName(sql) || "Tadorna variegata";
    const release = releaseRows().find((r: any) => r.scientific_name === scientificName);
    return [{
      scientific_name: scientificName,
      data_url: previewDuckPhotoDataURL(release?.common_name || scientificName),
      creator: "GBIF preview fixture",
      license: "CC_BY_4_0",
    }];
  }

  if (lower.includes("v_duckmarks")) {
    return semanticEntities
      .filter((e: any) => ["duckdb_ecosystem", "easter_egg", "culinary_decoy", "software_decoy", "format_adjacent"].includes(e.entity_class))
      .map((e: any) => ({ ...e, x_umap: Number(e.x_umap), y_umap: Number(e.y_umap), display_size: Number(e.display_size || 8) }))
      .sort((a: any, b: any) => Number(a.display_order) - Number(b.display_order));
  }

  if (lower.includes("semantic_entities")) {
    const query = extractSingleQuoted(sql);
    return semanticEntities
      .map((e: any) => ({
        ...e,
        similarity: scoreText(query, `${e.label} ${e.semantic_zone} ${e.short_context} ${e.rich_context}`)
      }))
      .sort((a: any, b: any) => b.similarity - a.similarity)
      .slice(0, 10);
  }

  return [];
}

export function useSQLQuery<T = any>(sql: string): QueryState<T> {
  const [state, setState] = useState<QueryState<T>>({ data: [], isLoading: true, error: null });

  useEffect(() => {
    let cancelled = false;
    setState((s) => ({ ...s, isLoading: true, error: null }));
    const handle = window.setTimeout(() => {
      if (cancelled) return;
      try {
        setState({ data: runMockQuery(sql) as T[], isLoading: false, error: null });
      } catch (err) {
        setState({ data: [], isLoading: false, error: err as Error });
      }
    }, 90);
    return () => {
      cancelled = true;
      window.clearTimeout(handle);
    };
  }, [sql]);

  return state;
}
