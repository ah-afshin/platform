#!/bin/sh
set -eu

image=platform-local/ubuntu-base:24.04.5
archive=ubuntu-base-24.04.5-base-amd64.tar.gz
sha=e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86
source=https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release

if [ "$(uname -m)" != x86_64 ]; then
    echo "This development bootstrap requires Linux x86_64." >&2
    exit 1
fi

if [ "$(docker image inspect --format '{{index .Config.Labels "org.platform.base.sha256"}}' "$image" 2>/dev/null || true)" = "$sha" ]; then
    echo "Verified base already present: $image"
    exit 0
fi

work=$(mktemp -d)
trap 'rm -f -- "$work/$archive" "$work/SHA256SUMS" "$work/SHA256SUMS.gpg"; rmdir -- "$work"' EXIT
cd "$work"
for file in SHA256SUMS SHA256SUMS.gpg "$archive"; do
    curl -fsSL --retry 2 --connect-timeout 15 --max-time 240 "$source/$file" -o "$file"
done
gpgv --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg SHA256SUMS.gpg SHA256SUMS
grep -Fx "$sha *$archive" SHA256SUMS
printf '%s  %s\n' "$sha" "$archive" | sha256sum --check
docker import --change "LABEL org.platform.base.sha256=$sha" "$archive" "$image"
