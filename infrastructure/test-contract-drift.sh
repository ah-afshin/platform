#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
mkdir -p "$temporary/contracts/openapi" "$temporary/packages/api-client/src"
cp contracts/openapi/v1.yaml "$temporary/contracts/openapi/v1.yaml"
cp packages/api-client/src/schema.ts "$temporary/packages/api-client/src/schema.ts"
printf '\n// deliberately stale test copy\n' >> "$temporary/packages/api-client/src/schema.ts"
if CONTRACT_EXPECTED_ROOT="$temporary" sh infrastructure/contracts.sh "${1:-platform}" --check; then
    echo 'ERROR: stale generated file was accepted' >&2
    exit 1
fi
echo 'Deliberately stale generated file rejected; repository artifacts untouched.'
