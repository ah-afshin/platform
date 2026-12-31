#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:-platform}
compose() { docker compose -p "$project" "$@"; }

compose up -d --wait --wait-timeout 60 db
compose build api-check contract-client
compose run --rm --no-deps api-check uv run --no-sync ruff format --check .
compose run --rm --no-deps api-check uv run --no-sync ruff check .
compose run --rm --no-deps api-check uv run --no-sync mypy config modules tests manage.py
compose run --rm --no-deps api-check uv run --no-sync python manage.py check
compose run --rm --no-deps api-check uv run --no-sync python manage.py makemigrations --check --dry-run
compose run --rm --no-deps api-check uv run --no-sync pytest --reuse-db
compose run --rm --no-deps web pnpm check
compose run --rm --no-deps web pnpm test:unit
sh infrastructure/contracts.sh "$project" --check
sh infrastructure/test-contract-drift.sh "$project"
