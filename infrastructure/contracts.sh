#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:-platform}
mode=${2:---check}
case "$mode" in --check|--write) ;; *) echo 'Use --check or --write' >&2; exit 2 ;; esac
compose() { docker compose -p "$project" "$@"; }
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
compose run -T --rm --no-deps api-check uv run --no-sync python manage.py spectacular \
    --urlconf config.catalog_urls --validate --fail-on-warn > "$temporary/v1.yaml"
compose run -T --rm --no-deps -v "$temporary:/generated" contract-client \
    pnpm exec openapi-typescript /generated/v1.yaml -o /generated/schema.ts
if [ "$mode" = --write ]; then
    mkdir -p contracts/openapi packages/api-client/src
    cp "$temporary/v1.yaml" contracts/openapi/v1.yaml
    cp "$temporary/schema.ts" packages/api-client/src/schema.ts
else
    expected=${CONTRACT_EXPECTED_ROOT:-.}
    if ! cmp -s "$expected/contracts/openapi/v1.yaml" "$temporary/v1.yaml"; then
        echo 'Generated schema is missing or stale: contracts/openapi/v1.yaml' >&2
        exit 3
    fi
    if ! cmp -s "$expected/packages/api-client/src/schema.ts" "$temporary/schema.ts"; then
        echo 'Generated types are missing or stale: packages/api-client/src/schema.ts' >&2
        exit 3
    fi
    echo 'Schema and generated TypeScript match.'
fi
