"""Run inside API on a NEW isolated DB at the PLT-002 migration baseline."""
import os
from datetime import timedelta

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django

django.setup()
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone

assert os.environ.get("IDENTITY_ACCEPTANCE") == "1", "Isolated synthetic database required"
executor = MigrationExecutor(connection)
assert not any(app == "accounts" for app, _ in executor.loader.applied_migrations)
state = executor.loader.project_state([("catalog", "0001_initial"), ("auth", "0012_alter_user_first_name_max_length")])
User = state.apps.get_model("auth", "User")
Course = state.apps.get_model("catalog", "Course")
Offering = state.apps.get_model("catalog", "Offering")
Event = state.apps.get_model("catalog", "CatalogEvent")
assert not any(model.objects.exists() for model in (User, Course, Offering, Event)), "Use a NEW isolated database"
User.objects.create(username="synthetic-upgrade-staff", password="!", is_staff=True, is_active=True)
course = Course.objects.create(slug="upgrade-marker", title="Synthetic", summary="Summary", prerequisites="C", syllabus="ARM", state="published", ever_published=True)
now = timezone.now()
offering = Offering.objects.create(course=course, instructor_label="Display only", starts_at=now+timedelta(days=2), ends_at=now+timedelta(days=3), enrollment_deadline=now+timedelta(days=1), capacity=5, price_irr=100, state="published", ever_published=True)
Event.objects.create(actor="staff:synthetic-upgrade", action="publish", object_type="offering", object_id=offering.pk)
snapshots = {}
with connection.cursor() as cursor:
    for table in ["auth_user", "catalog_course", "catalog_offering", "catalog_catalogevent"]:
        columns = [column.name for column in connection.introspection.get_table_description(cursor, table)]
        sql = "SELECT " + ",".join(connection.ops.quote_name(column) for column in columns) + " FROM " + connection.ops.quote_name(table) + " ORDER BY id"
        cursor.execute(sql)
        snapshots[table] = (sql, cursor.fetchall())
call_command("migrate", interactive=False)
with connection.cursor() as cursor:
    for table, (sql, rows) in snapshots.items():
        cursor.execute(sql)
        assert cursor.fetchall() == rows, table + " changed across upgrade"
print("Populated PLT-002 upgrade preserved staff, course/offering IDs, content and publication audit rows.")
