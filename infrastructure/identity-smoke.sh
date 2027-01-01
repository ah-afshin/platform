#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
project=${1:?Supply a dedicated PLT-003 project name}
case "$project" in plt003-*|platform-ci-identity) ;; *) echo 'Use a dedicated identity test project' >&2; exit 2;; esac
export WEB_PORT=3033 API_PORT=8033
compose() {
    if [ -n "${BROWSER_COMPOSE_OVERRIDE:-}" ]; then
        set -- -f "$BROWSER_COMPOSE_OVERRIDE" "$@"
    fi
    if [ -n "${IDENTITY_COMPOSE_OVERRIDE:-}" ]; then
        set -- -f "$IDENTITY_COMPOSE_OVERRIDE" "$@"
    fi
    docker compose -p "$project" -f compose.yaml -f compose.identity.yaml "$@"
}
if [ "${IDENTITY_BUILD:-1}" = 1 ]; then compose build db identity-db api web; fi
compose up -d --wait --wait-timeout 180 db identity-db keycloak mailpit
compose run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput
compose up -d --wait --wait-timeout 90 api web
compose exec -T api /app/.venv/bin/python -c 'import json; from urllib.request import urlopen; issuer="http://identity.localhost:8080/realms/platform"; assert json.load(urlopen(issuer+"/.well-known/openid-configuration",timeout=5))["issuer"]==issuer; print("Compose API canonical issuer verified")'
if [ "${IDENTITY_BROWSER:-1}" = 1 ]; then
    export IDENTITY_TEST_STAFF_PASSWORD="$(openssl rand -hex 32)"
    mkdir -p .verification/identity
    fixture=".verification/identity/$project-fixture.json"
    compose run -T --rm --no-deps -e IDENTITY_ACCEPTANCE=1 -e IDENTITY_TEST_STAFF_PASSWORD api uv run --no-sync python manage.py seed_identity_acceptance > "$fixture"
    IDENTITY_TEST_OFFERING_A=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["offering_a"])' "$fixture")
    IDENTITY_TEST_OFFERING_B=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["offering_b"])' "$fixture")
    export IDENTITY_TEST_OFFERING_A IDENTITY_TEST_OFFERING_B
    compose build browser
    compose run --rm --no-deps browser pnpm test:identity
    unset IDENTITY_TEST_STAFF_PASSWORD
fi
restore() { compose up -d --wait --wait-timeout 180 keycloak; }
trap restore EXIT
trap 'exit 1' INT TERM
compose stop keycloak
python3 - <<'PY'
from urllib.error import HTTPError
from urllib.request import urlopen
def status(path):
    try:
        return urlopen('http://localhost:8033' + path, timeout=10).status
    except HTTPError as error:
        return error.code
assert status('/api/v1/offerings/') == 200
assert status('/health/live') == 200
assert status('/auth/login/') == 503
assert status('/auth/callback/?code=synthetic&state=invalid') == 401
assert status('/api/v1/me/') == 401
print('Real identity outage: public catalog/liveness preserved; login fails closed; invalid callback and anonymous profile denied.')
PY
restore
trap - EXIT INT TERM
compose exec -T api /app/.venv/bin/python -c 'import json; from urllib.request import urlopen; issuer="http://identity.localhost:8080/realms/platform"; assert json.load(urlopen(issuer+"/.well-known/openid-configuration",timeout=5))["issuer"]==issuer; print("Identity restart discovery verified; volumes retained")'
