#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:-platform}
compose() { docker compose -p "$project" "$@"; }

compose up -d --wait --wait-timeout 60 db
compose build api-check
compose run --rm --no-deps api-check uv run --no-sync ruff format --check .
compose run --rm --no-deps api-check uv run --no-sync ruff check .
compose run --rm --no-deps api-check uv run --no-sync mypy config tests manage.py
compose run --rm --no-deps api-check uv run --no-sync python manage.py check
compose run --rm --no-deps api-check uv run --no-sync pytest --reuse-db
compose run --rm --no-deps web pnpm check
