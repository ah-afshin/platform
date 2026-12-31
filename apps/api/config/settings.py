import os

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = False
ALLOWED_HOSTS = ["api", "localhost", "127.0.0.1"]
ROOT_URLCONF = "config.urls"
AUTH_USER_MODEL = "auth.User"  # Internal staff only; see ADR 012 before changing this.
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "modules.catalog",
    "modules.accounts",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "modules.accounts.middleware.PublicSessionBoundary",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
STATIC_URL = "/static/"
STATIC_ROOT = "/app/staticfiles"
LANGUAGE_CODE = "fa"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("POSTGRES_HOST", "db"),
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "OPTIONS": {"connect_timeout": 2, "options": "-c statement_timeout=2000"},
    }
}

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "UNAUTHENTICATED_USER": None,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Platform public catalog API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": "/api/v1",
}

# Explicit opt-in for local/isolated-CI identity only; production remains undecided.
IDENTITY_ENABLED = os.environ.get("IDENTITY_MODE") == "local-ci"
IDENTITY_ISSUER = "http://identity.localhost:8080/realms/platform"
IDENTITY_ORIGIN = "http://localhost:3033"
IDENTITY_CLIENT_SECRET = os.environ.get("IDENTITY_CLIENT_SECRET", "")
if IDENTITY_ENABLED and not IDENTITY_CLIENT_SECRET:
    raise ValueError("Local identity requires IDENTITY_CLIENT_SECRET")
CSRF_TRUSTED_ORIGINS = [IDENTITY_ORIGIN] if IDENTITY_ENABLED else []
# Capture only: never configure a relay or a production SMTP host here.
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if IDENTITY_ENABLED
    else "django.core.mail.backends.dummy.EmailBackend"
)
EMAIL_HOST = "mailpit"
EMAIL_PORT = 1025
EMAIL_TIMEOUT = 5
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"auth_query": {"()": "modules.accounts.logging.RedactAuthQuery"}},
    "loggers": {"django.server": {"filters": ["auth_query"]}},
}
