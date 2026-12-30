#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:?Supply a dedicated disposable project name}
compose() { docker compose -p "$project" "$@"; }
compose build db api
compose up -d --wait db
# On an empty dedicated volume this is the exact PLT-001 migration baseline.
compose run --rm --no-deps api uv run --no-sync python manage.py migrate contenttypes 0002 --noinput
compose run -T --rm --no-deps api uv run --no-sync python - <<'PY'
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT app, name FROM django_migrations ORDER BY app, name")
    assert cursor.fetchall() == [("contenttypes", "0001_initial"), ("contenttypes", "0002_remove_content_type_name")]
    cursor.execute("CREATE TABLE plt002_upgrade_marker (value integer NOT NULL)")
    cursor.execute("INSERT INTO plt002_upgrade_marker VALUES (1)")
print("PLT-001 baseline verified; marker written.")
PY
compose run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput
compose run -T --rm --no-deps api uv run --no-sync python - <<'PY'
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder
assert MigrationRecorder.Migration.objects.filter(app="catalog", name="0001_initial").exists()
with connection.cursor() as cursor:
    cursor.execute("SELECT value FROM plt002_upgrade_marker")
    assert cursor.fetchall() == [(1,)]
print("Upgrade succeeded without volume reset; marker preserved.")
PY
# Preserve the volume for inspection. This script intentionally requires a new project per run.
compose down
