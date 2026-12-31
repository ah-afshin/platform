#!/bin/sh
# Optional official-source fallback for WSL daemon DNS/IPv6 failures. No daemon changes.
set -eu
cd "$(dirname "$0")/.."
mkdir -p .verification/identity/cache
export GODEBUG=netdns=cgo
copy() {
    name=$1
    reference=$2
    digest=$3
    skopeo copy --override-os linux --override-arch amd64 "docker://$reference@$digest" "dir:.verification/identity/cache/$name"
    skopeo copy "dir:.verification/identity/cache/$name" "docker-archive:.verification/identity/cache/$name.tar:$reference"
    docker load -i ".verification/identity/cache/$name.tar"
}
copy keycloak quay.io/keycloak/keycloak:26.8.3 sha256:d4b6ba7b426d96b94d4b47d631d6eaa435c86a4857785491522aec92c51bc222
copy mailpit ghcr.io/axllent/mailpit:v1.35.1 sha256:1f1a10999bb1ff72519f4d2693b1e08d878dd90f3beeb6abb5ecf1889f960721
cat > .verification/identity/cache.yaml <<'YAML'
services:
  keycloak:
    image: quay.io/keycloak/keycloak:26.8.3
    pull_policy: never
  mailpit:
    image: ghcr.io/axllent/mailpit:v1.35.1
    pull_policy: never
YAML
printf '%s\n' 'Verified source images imported. Add -f .verification/identity/cache.yaml after the identity overlay.'
