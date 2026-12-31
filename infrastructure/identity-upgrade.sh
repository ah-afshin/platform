#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:?Supply a NEW isolated project name}
compose() { docker compose -p "$project" "$@"; }
compose build db api
compose up -d --wait db
for app in contenttypes auth admin sessions; do
    compose run --rm --no-deps api uv run --no-sync python manage.py migrate "$app" --noinput
done
compose run --rm --no-deps api uv run --no-sync python manage.py migrate catalog 0001 --noinput
compose run -T --rm --no-deps -e IDENTITY_ACCEPTANCE=1 api uv run --no-sync python - < infrastructure/identity-upgrade.py
compose down
