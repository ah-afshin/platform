from django.urls import path

from modules.catalog.api import CourseDetail, OfferingList

urlpatterns = [
    path("api/v1/offerings/", OfferingList.as_view()),
    path("api/v1/courses/<slug:slug>/", CourseDetail.as_view()),
]
