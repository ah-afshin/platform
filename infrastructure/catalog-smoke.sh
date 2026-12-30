#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:?Supply a dedicated unseeded disposable project name}
compose() { docker compose -p "$project" "$@"; }
stopped=0
restore() {
    if [ "$stopped" = 1 ]; then compose up -d --wait api >&2 || true; fi
}
trap restore EXIT
trap 'exit 1' INT TERM
browser() {
    compose run --rm --no-deps -e CATALOG_EXPECT="$1" browser pnpm test:catalog
}
browser empty
compose exec -T api uv run --no-sync python manage.py seed_catalog
browser ready
compose exec -T -e CATALOG_TEST_ALLOW_SYNTHETIC=1 api uv run --no-sync python manage.py shell < infrastructure/catalog-refresh.py
stopped=1
compose stop api
browser unavailable
compose up -d --wait api
stopped=0
browser ready
