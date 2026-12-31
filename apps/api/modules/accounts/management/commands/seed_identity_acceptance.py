import io
import json
import os
from typing import Any

from django.contrib.auth.models import Permission, User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from modules.catalog.selectors import public_offerings


class Command(BaseCommand):
    help = "Explicit synthetic identity browser fixture; isolated acceptance databases only."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        password = os.environ.get("IDENTITY_TEST_STAFF_PASSWORD", "")
        if os.environ.get("IDENTITY_ACCEPTANCE") != "1" or len(password) < 24:
            raise CommandError("Requires isolated acceptance opt-in and an ephemeral staff password.")
        call_command("seed_catalog", stdout=io.StringIO())
        user, _ = User.objects.get_or_create(username="identity-acceptance-staff")
        user.is_staff = True
        user.is_active = True
        user.is_superuser = False
        user.set_password(password)
        user.save()
        permissions = {
            "accounts": [
                "add_invitation",
                "change_invitation",
                "view_invitation",
                "view_account",
                "change_account",
            ],
            "catalog": [
                "add_teachingassignment",
                "change_teachingassignment",
                "view_teachingassignment",
                "view_offering",
                "view_course",
            ],
        }
        user.user_permissions.clear()
        for app, codenames in permissions.items():
            user.user_permissions.add(
                *Permission.objects.filter(content_type__app_label=app, codename__in=codenames)
            )
        offerings = list(public_offerings().values_list("pk", flat=True)[:2])
        if len(offerings) != 2:
            raise CommandError("Use a fresh isolated database with two eligible synthetic offerings.")
        self.stdout.write(json.dumps({"offering_a": str(offerings[0]), "offering_b": str(offerings[1])}))
