from django.contrib import admin
from django.urls import path

from config import health
from config.catalog_urls import urlpatterns as catalog_patterns
from modules.accounts import views as accounts
from modules.catalog.teaching import teaching

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/live", health.live),
    path("health/ready", health.ready),
]
urlpatterns += catalog_patterns
urlpatterns += [
    path("auth/login/", accounts.login),
    path("auth/callback/", accounts.callback),
    path("auth/logout/", accounts.logout),
    path("api/v1/me/", accounts.me),
    path("auth/invitations/accept/", accounts.accept),
    path("api/v1/teaching/", teaching),
    path("api/v1/teaching/<uuid:offering_id>/", teaching),
]
