UV_RUN ?= uv run --no-project --with-requirements requirements.txt
PNPM ?= pnpm

.PHONY: help validate preview build-db load-md deploy smoke-md verify-submission zip

help:
	@echo "Targets:"
	@echo "  validate  - validate seed CSVs"
	@echo "  preview   - run local Vite preview"
	@echo "  build-db  - build local DuckDB database"
	@echo "  load-md   - load seed data into MotherDuck"
	@echo "  deploy    - create/update the MotherDuck Dive"
	@echo "  smoke-md  - run MotherDuck smoke checks"
	@echo "  verify-submission - run local/live checks and write temp evidence"
	@echo "  zip       - create project zip"

validate:
	$(UV_RUN) python scripts/validate_seed.py

preview:
	cd .dive-preview && $(PNPM) install && $(PNPM) dev

build-db:
	$(UV_RUN) python scripts/build_seed_database.py --database what_the_duck.duckdb

load-md:
	$(UV_RUN) python scripts/load_motherduck.py --database what_the_duck_db --embedding-mode motherduck

deploy:
	$(UV_RUN) python scripts/deploy_dive.py --database what_the_duck_db

smoke-md:
	$(UV_RUN) python scripts/load_motherduck.py --database what_the_duck_db --smoke-only

verify-submission:
	$(UV_RUN) python scripts/verify_submission.py --database what_the_duck_db

zip:
	cd .. && zip -r what-the-duck.zip what-the-duck -x "what-the-duck/.dive-preview/node_modules/*" "what-the-duck/*.duckdb"
