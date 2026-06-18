UV_RUN := uv run --no-project --with-requirements requirements.txt

.PHONY: data validate test create-dive force-new-dive smoke render-dive-sql zip clean

data:
	$(UV_RUN) python scripts/generate_duckworth_data.py

validate:
	$(UV_RUN) python scripts/validate_synthetic_data.py

test:
	$(UV_RUN) --with pytest python -m pytest tests -q

create-dive:
	$(UV_RUN) python scripts/load_to_motherduck.py --create-dive

force-new-dive:
	$(UV_RUN) python scripts/load_to_motherduck.py --create-dive --force-new-dive

smoke:
	$(UV_RUN) python scripts/load_to_motherduck.py --smoke-only

render-dive-sql:
	$(UV_RUN) python scripts/render_create_dive_sql.py

zip:
	cd .. && zip -r duckworth.zip duckworth -x "duckworth/.venv/*" "duckworth/__pycache__/*"

clean:
	rm -f data/*.csv sql/05_create_dive.sql
