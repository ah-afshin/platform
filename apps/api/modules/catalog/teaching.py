from uuid import UUID

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET

from modules.accounts.interfaces import current_account
from modules.catalog.models import TeachingAssignment


@require_GET
def teaching(request: HttpRequest, offering_id: UUID | None = None) -> JsonResponse:
    account = current_account(request)
    if account is None:
        return JsonResponse({"code": "authentication_required"}, status=401)
    assignments = TeachingAssignment.objects.filter(
        account=account, account__instructor_eligible=True, is_active=True
    ).select_related("offering__course")
    if offering_id is not None:
        assignments = assignments.filter(offering_id=offering_id)
        if not assignments.exists():
            return JsonResponse({"code": "not_found"}, status=404)
    return JsonResponse(
        {
            "results": [
                {
                    "id": str(row.offering_id),
                    "title": row.offering.course.title,
                    "instructor_label": row.offering.instructor_label,
                    "starts_at": row.offering.starts_at.isoformat(),
                    "ends_at": row.offering.ends_at.isoformat(),
                }
                for row in assignments
            ]
        }
    )
