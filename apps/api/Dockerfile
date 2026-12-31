FROM platform-local/ubuntu-base:24.04.5 AS runtime

RUN apt-get update -o Acquire::Languages=none \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ca-certificates python3-venv \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/tooling \
    && /opt/tooling/bin/pip install --no-cache-dir uv==0.12.21

ENV PATH=/opt/tooling/bin:$PATH \
    UV_PYTHON_DOWNLOADS=never \
    UV_HTTP_TIMEOUT=180 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY apps/api/pyproject.toml apps/api/uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --python /usr/bin/python3
COPY apps/api/ ./
RUN DJANGO_SECRET_KEY=build-only POSTGRES_DB=unused POSTGRES_USER=unused POSTGRES_PASSWORD=unused \
    uv run --no-sync python manage.py collectstatic --noinput

CMD ["uv", "run", "--no-sync", "python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]

FROM runtime AS checks
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --python /usr/bin/python3
