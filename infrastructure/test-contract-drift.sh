#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
mkdir -p "$temporary/contracts/openapi" "$temporary/packages/api-client/src"
cp contracts/openapi/v1.yaml "$temporary/contracts/openapi/v1.yaml"
cp packages/api-client/src/schema.ts "$temporary/packages/api-client/src/schema.ts"
printf '\n// deliberately stale test copy\n' >> "$temporary/packages/api-client/src/schema.ts"
expect_drift() {
    result=0
    CONTRACT_EXPECTED_ROOT="$temporary" sh infrastructure/contracts.sh "${1:-platform}" --check || result=$?
    if [ "$result" != 3 ]; then
        echo "Expected drift exit 3, got $result; generator failures do not count as detection." >&2
        exit 1
    fi
}
expect_drift "${1:-platform}"
rm "$temporary/packages/api-client/src/schema.ts"
expect_drift "${1:-platform}"
echo 'Stale and missing generated files rejected; repository artifacts untouched.'
