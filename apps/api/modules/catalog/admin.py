from __future__ import annotations

from typing import Any

from django.contrib import admin
from django.contrib.auth.models import User
from django.db.models import Model
from django.forms import ModelForm
from django.http import HttpRequest

from modules.catalog.models import CatalogEvent, Course, Offering, TeachingAssignment
from modules.catalog.services import save_content, set_teaching_assignment


class ContentAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    actions = None
    list_filter = ("state",)
    readonly_fields = ("id", "ever_published")

    def has_delete_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    def get_readonly_fields(self, request: HttpRequest, obj: Any = None) -> tuple[str, ...]:
        stable = ("slug",) if isinstance(obj, Course) else ("course",) if obj else ()
        return self.readonly_fields + stable

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        permitted = super().has_change_permission(request, obj)
        if obj and obj.ever_published:
            return permitted and request.user.has_perm(f"catalog.publish_{obj._meta.model_name}")
        return permitted

    def save_model(self, request: HttpRequest, obj: Any, form: ModelForm[Any], change: bool) -> None:
        assert isinstance(request.user, User)
        save_content(actor=request.user, obj=obj)


@admin.register(TeachingAssignment)
class TeachingAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    actions = None
    list_display = ("account", "offering", "is_active")

    def get_readonly_fields(self, request: HttpRequest, obj: Any = None) -> tuple[str, ...]:
        return ("account", "offering") if obj else ()

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def save_model(self, request: HttpRequest, obj: Any, form: ModelForm[Any], change: bool) -> None:
        assert isinstance(request.user, User)
        assignment = set_teaching_assignment(
            actor=request.user, account_id=obj.account_id, offering_id=obj.offering_id, active=obj.is_active
        )
        obj.__dict__.update(assignment.__dict__)


@admin.register(Course)
class CourseAdmin(ContentAdmin):
    list_display = ("title", "slug", "state")
    search_fields = ("title", "slug")


@admin.register(Offering)
class OfferingAdmin(ContentAdmin):
    list_display = ("course", "instructor_label", "starts_at", "price_irr", "state")
    list_select_related = ("course",)


@admin.register(CatalogEvent)
class CatalogEventAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("occurred_at", "actor", "action", "object_type", "object_id")

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: CatalogEvent | None = None) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: CatalogEvent | None = None) -> bool:
        return False
