#!/bin/sh
# Official-source fallback when Docker daemon DNS differs from WSL libc DNS.
set -eu
cd "$(dirname "$0")/.."
export GODEBUG=netdns=cgo
export PLAYWRIGHT_IMAGE_CACHE=${PLAYWRIGHT_IMAGE_CACHE:-.verification/identity/playwright-official}
mkdir -p "$PLAYWRIGHT_IMAGE_CACHE"
reference=mcr.microsoft.com/playwright:v1.66.1-noble
digest=sha256:6e51ecafc37cbc4a35e851b5610767561f89e7f0de7d2e91032b74a24f854199
verify_cache() {
python3 - <<'PY'
import hashlib
import json
import os
import sys
from pathlib import Path
cache = Path(os.environ['PLAYWRIGHT_IMAGE_CACHE'])
def require(condition):
    if not condition:
        raise ValueError('Pinned browser cache verification failed')
try:
    raw = (cache / 'manifest.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest() == '6e4815b5ff11cda4a541946976a4d75be8ad3aa034198628327e1e251067d79e')
    manifest = json.loads(raw)
    for descriptor in [manifest['config'], *manifest['layers']]:
        algorithm, expected = descriptor['digest'].split(':')
        require(algorithm == 'sha256')
        path = cache / expected
        require(path.stat().st_size == descriptor['size'])
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        require(digest.hexdigest() == expected)
except (OSError, KeyError, ValueError):
    sys.exit(1)
print('Pinned amd64 manifest, config and every cached layer verified')
PY
}
if ! verify_cache; then
    skopeo copy --override-os linux --override-arch amd64 "docker://$reference@$digest" "dir:$PLAYWRIGHT_IMAGE_CACHE"
    verify_cache
fi
skopeo copy "dir:$PLAYWRIGHT_IMAGE_CACHE" "docker-archive:.verification/identity/playwright-official.tar:$reference"
docker load -i .verification/identity/playwright-official.tar
cat > .verification/identity/browser-cache.yaml <<'YAML'
services:
  browser:
    build:
      args:
        PLAYWRIGHT_BROWSER_IMAGE: mcr.microsoft.com/playwright:v1.66.1-noble
YAML
printf '%s\n' 'Verified official browser image imported; append -f .verification/identity/browser-cache.yaml for builds.'
