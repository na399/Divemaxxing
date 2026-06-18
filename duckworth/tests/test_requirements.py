from pathlib import Path


REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"


def test_duckdb_requirement_stays_within_motherduck_supported_range():
    lines = REQUIREMENTS.read_text(encoding="utf-8").splitlines()
    duckdb_lines = [line.strip() for line in lines if line.strip().startswith("duckdb")]
    assert duckdb_lines == ["duckdb>=1.2.0,<1.5.4"]
