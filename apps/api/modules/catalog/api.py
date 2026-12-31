import uuid
from typing import Any

from django.db import DatabaseError
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.catalog.models import Course, Offering
from modules.catalog.selectors import public_courses, public_offerings


class OfferingSerializer(serializers.ModelSerializer):  # type: ignore[type-arg]
    course_slug = serializers.CharField(source="course.slug")
    course_title = serializers.CharField(source="course.title")
    course_summary = serializers.CharField(source="course.summary")
    price_irr = serializers.RegexField(regex=r"^[0-9]+$", read_only=True)
    currency = serializers.ChoiceField(choices=["IRR"], default="IRR", read_only=True)

    class Meta:
        model = Offering
        fields = (
            "id",
            "course_slug",
            "course_title",
            "course_summary",
            "instructor_label",
            "starts_at",
            "ends_at",
            "enrollment_deadline",
            "price_irr",
            "currency",
        )
        read_only_fields = fields


class CourseSerializer(serializers.ModelSerializer):  # type: ignore[type-arg]
    offerings = OfferingSerializer(source="public_offerings", many=True, read_only=True)

    class Meta:
        model = Course
        fields = ("id", "slug", "title", "summary", "prerequisites", "syllabus", "offerings")
        read_only_fields = fields


class OfferingPageSerializer(serializers.Serializer):  # type: ignore[type-arg]
    count = serializers.IntegerField(min_value=0)
    next = serializers.IntegerField(allow_null=True)
    previous = serializers.IntegerField(allow_null=True)
    results = OfferingSerializer(many=True)


class CatalogErrorSerializer(serializers.Serializer):  # type: ignore[type-arg]
    code = serializers.CharField()
    message = serializers.CharField()
    request_id = serializers.UUIDField()


class CatalogView(APIView):
    http_method_names = ["get", "head", "options"]

    def finalize_response(self, request: Request, response: Response, *args: Any, **kwargs: Any) -> Response:
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response

    def handle_exception(self, exc: Exception) -> Response:
        if isinstance(exc, DatabaseError):
            status, code, message = 503, "catalog_unavailable", "The catalog is temporarily unavailable."
        elif isinstance(exc, (Http404, NotFound)):
            status, code, message = 404, "not_found", "The resource was not found."
        elif isinstance(exc, APIException):
            status = exc.status_code
            code = str(exc.default_code)
            message = "Invalid request." if status == 400 else "The request is not supported."
        else:
            return super().handle_exception(exc)
        return Response({"code": code, "message": message, "request_id": str(uuid.uuid4())}, status=status)


class OfferingList(CatalogView):
    @extend_schema(
        operation_id="offerings_list",
        parameters=[OpenApiParameter("page", int, description="Positive page number; fixed page size 20.")],
        responses={
            200: OfferingPageSerializer,
            400: CatalogErrorSerializer,
            404: CatalogErrorSerializer,
            503: CatalogErrorSerializer,
        },
    )
    def get(self, request: Request) -> Response:
        raw = request.query_params.get("page", "1")
        if not raw.isascii() or not raw.isdecimal() or len(raw) > 9 or int(raw) < 1:
            raise ValidationError("page must be a positive integer")
        page = int(raw)
        rows = public_offerings(at=timezone.now())
        count = rows.count()
        offset = (page - 1) * 20
        if page > 1 and offset >= count:
            raise NotFound()
        return Response(
            {
                "count": count,
                "next": page + 1 if offset + 20 < count else None,
                "previous": page - 1 if page > 1 else None,
                "results": OfferingSerializer(rows[offset : offset + 20], many=True).data,
            }
        )


class CourseDetail(CatalogView):
    @extend_schema(
        operation_id="courses_retrieve",
        responses={200: CourseSerializer, 404: CatalogErrorSerializer, 503: CatalogErrorSerializer},
    )
    def get(self, request: Request, slug: str) -> Response:
        course = get_object_or_404(public_courses(at=timezone.now()), slug=slug)
        return Response(CourseSerializer(course).data)
