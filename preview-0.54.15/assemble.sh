#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
pkg=macaque-classic_0.54.15_amd64.deb
tmp=$(mktemp ./.package.XXXXXX)
trap 'rm -f "$tmp"' EXIT
cat package/block{00..13} > "$tmp"
echo "55d0fe2796c41f1bf076695055a0a16c3a44884991a01c4f9dfdb7d9a6add93d  $tmp" | sha256sum -c -
chmod 644 "$tmp"
mv -T "$tmp" "$pkg"
sha256sum -c "$pkg.sha256"
