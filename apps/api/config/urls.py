from django.contrib import admin
from django.urls import path

from config import health
from config.catalog_urls import urlpatterns as catalog_patterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/live", health.live),
    path("health/ready", health.ready),
]
urlpatterns += catalog_patterns
