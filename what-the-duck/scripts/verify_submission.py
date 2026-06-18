#!/usr/bin/env python3
"""Run Duckmaxxing submission checks and write a timestamped evidence packet."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class CheckResult:
    name: str
    command: list[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def run_command(name: str, command: list[str], cwd: Path) -> CheckResult:
    proc = subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False)
    return CheckResult(
        name=name,
        command=command,
        returncode=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
    )


def command_text(command: list[str]) -> str:
    return " ".join(command)


def sql_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def run_radar_probe(database: str, preset_id: str) -> dict[str, object]:
    token = os.getenv("MOTHERDUCK_TOKEN") or os.getenv("motherduck_token")
    if not token:
        raise RuntimeError("Set MOTHERDUCK_TOKEN or motherduck_token to run live MotherDuck probes.")
    try:
        import duckdb
    except ImportError as exc:
        raise RuntimeError("duckdb is required for live MotherDuck probes.") from exc

    con = duckdb.connect(f"md:{database}?motherduck_token={token}")
    rows = con.execute(
        f"""
        SELECT
          s.label,
          s.semantic_zone,
          s.entity_class,
          ROUND(array_cosine_similarity(q.query_embedding, s.embedding_rich), 4) AS similarity
        FROM what_the_duck.v_semantic_search_index AS s,
             what_the_duck.preset_query_embeddings AS q
        WHERE s.embedding_rich IS NOT NULL
          AND q.query_embedding IS NOT NULL
          AND q.preset_id = {sql_literal(preset_id)}
        ORDER BY similarity DESC
        LIMIT 5;
        """
    ).fetchall()
    if not rows:
        raise RuntimeError(f"Semantic radar probe returned no rows for preset {preset_id!r}.")
    return {
        "preset_id": preset_id,
        "rows": [
            {
                "label": str(row[0]),
                "semantic_zone": str(row[1]),
                "entity_class": str(row[2]),
                "similarity": float(row[3]),
            }
            for row in rows
        ],
    }


def write_report(
    report_path: Path,
    metadata: dict[str, object],
    results: list[CheckResult],
    radar_probe: dict[str, object],
    started_at: datetime,
) -> None:
    lines: list[str] = []
    lines.append("# Duckmaxxing Submission Verification")
    lines.append("")
    lines.append(f"- Generated at: `{started_at.isoformat()}`")
    lines.append(f"- Dive URL: {metadata.get('url', '')}")
    lines.append(f"- Live version in metadata: `{metadata.get('current_version', '')}`")
    lines.append(f"- Database: `{metadata.get('database', '')}`")
    lines.append("")
    lines.append("## Checks")
    lines.append("")
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        lines.append(f"### {status}: {result.name}")
        lines.append("")
        lines.append(f"Command: `{command_text(result.command)}`")
        lines.append("")
        if result.stdout.strip():
            lines.append("Stdout:")
            lines.append("```text")
            lines.append(result.stdout.strip())
            lines.append("```")
        if result.stderr.strip():
            lines.append("Stderr:")
            lines.append("```text")
            lines.append(result.stderr.strip())
            lines.append("```")
        lines.append("")
    lines.append("## Live Semantic Radar Probe")
    lines.append("")
    lines.append(f"- Preset: `{radar_probe['preset_id']}`")
    for row in radar_probe["rows"]:  # type: ignore[index]
        lines.append(
            f"- `{row['similarity']:.4f}` {row['label']} "
            f"({row['semantic_zone']}, {row['entity_class']})"
        )
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    if all(result.ok for result in results):
        lines.append("All automated submission checks passed.")
    else:
        lines.append("One or more automated submission checks failed.")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="what_the_duck_db")
    parser.add_argument("--preset-id", default="lakehouse")
    parser.add_argument("--output-dir", default="../temp/duckmaxxing-submission")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    output_dir = (root / args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    started_at = datetime.now(timezone.utc)
    stamp = started_at.strftime("%Y%m%dT%H%M%SZ")

    metadata_path = root / "dives" / "what-the-duck" / "dive_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if not metadata.get("id") or not metadata.get("url") or not metadata.get("current_version"):
        raise SystemExit("Dive metadata is incomplete; deploy before verifying submission.")

    commands = [
        (
            "Seed validation",
            ["uv", "run", "--no-project", "--with-requirements", "requirements.txt", "python", "scripts/validate_seed.py"],
        ),
        (
            "Static tests",
            [
                "uv",
                "run",
                "--no-project",
                "--with-requirements",
                "requirements.txt",
                "--with",
                "pytest",
                "python",
                "-m",
                "pytest",
                "tests",
                "-q",
            ],
        ),
        ("Preview build", ["pnpm", "--dir", ".dive-preview", "build"]),
        (
            "Rendered preview panels",
            [
                "uv",
                "run",
                "--no-project",
                "--with",
                "playwright",
                "python",
                "scripts/verify_rendered_preview.py",
                "--output-dir",
                args.output_dir,
                "--stamp",
                stamp,
            ],
        ),
        (
            "MotherDuck smoke",
            [
                "uv",
                "run",
                "--no-project",
                "--with-requirements",
                "requirements.txt",
                "python",
                "scripts/load_motherduck.py",
                "--database",
                args.database,
                "--smoke-only",
            ],
        ),
    ]
    results = [run_command(name, command, root) for name, command in commands]
    radar_probe = run_radar_probe(args.database, args.preset_id)

    payload = {
        "generated_at": started_at.isoformat(),
        "metadata": metadata,
        "checks": [
            {
                "name": result.name,
                "command": result.command,
                "returncode": result.returncode,
                "ok": result.ok,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
            for result in results
        ],
        "radar_probe": radar_probe,
    }
    json_path = output_dir / f"duckmaxxing-verification-{stamp}.json"
    report_path = output_dir / f"duckmaxxing-verification-{stamp}.md"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_report(report_path, metadata, results, radar_probe, started_at)

    print(f"Wrote verification JSON: {json_path}")
    print(f"Wrote verification report: {report_path}")
    if not all(result.ok for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
