#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
project=${1:-platform}
stopped=0

compose() {
    docker compose -p "$project" "$@"
}

restore() {
    if [ "$stopped" = 1 ]; then
        compose up -d --wait --wait-timeout 60 db >&2 || true
    fi
}
trap restore EXIT
trap 'exit 1' INT TERM

api() {
    compose exec -T -e EXPECT_READY="$1" web node --input-type=module - <<'JS'
import assert from "node:assert/strict";
const api = process.env.API_BASE_URL;
const fetchHealth = (path) => fetch(new URL(path, api), {signal: AbortSignal.timeout(4500)});
const live = await fetchHealth("/health/live");
assert.equal(live.status, 200);
assert.deepEqual(await live.json(), {status: "ok"});
const ready = await fetchHealth("/health/ready");
const body = await ready.json();
assert.equal(ready.status, Number(process.env.EXPECT_READY));
if (ready.ok) {
  assert.deepEqual(body, {status: "ready"});
} else {
  assert.equal(body.code, "database_unavailable");
  assert.deepEqual(Object.keys(body).sort(), ["code", "message"]);
}
console.log(`API live=200 ready=${ready.status}`);
JS
}

browser() {
    if [ "${SMOKE_BROWSER:-1}" = 1 ]; then
        compose run --rm --no-deps -e PLAYWRIGHT_EXPECT="$1" browser
    fi
}

api 200
browser ready
stopped=1
compose stop db
api 503
browser database
compose up -d --wait --wait-timeout 60 db
stopped=0
api 200
browser ready
