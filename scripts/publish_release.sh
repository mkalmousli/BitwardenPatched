#!/usr/bin/env bash
# Sign the files in out/ and (re)create their GitHub release:  publish_release.sh <target> <tag> <patch-hash>
set -euo pipefail
target=$1 tag=$2 ph=$3
: "${APT_SIGNING_KEY:?signing key secret is missing}" "${APT_SIGNING_FINGERPRINT:?signing fingerprint variable is missing}"
export GNUPGHOME
GNUPGHOME=$(mktemp -d)
trap 'gpgconf --kill all; rm -rf "$GNUPGHOME"' EXIT
base64 -d <<<"$APT_SIGNING_KEY" | gpg --batch --quiet --import

# RPM signatures live inside the package, so sign before any checksum is taken.
if compgen -G 'out/*.rpm' >/dev/null; then
  command -v rpmsign >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq rpm; }
  rpmsign --define "_gpg_name $APT_SIGNING_FINGERPRINT" --addsign out/*.rpm
  gpg --armor --export "$APT_SIGNING_FINGERPRINT" > "$GNUPGHOME/public.asc"
  mkdir "$GNUPGHOME/rpmdb"
  rpmkeys --dbpath "$GNUPGHOME/rpmdb" --import "$GNUPGHOME/public.asc"
  rpmkeys --dbpath "$GNUPGHOME/rpmdb" --checksig out/*.rpm
fi

python3 release.py "$target" "$tag" "$ph" > notes.md
(cd out && sha256sum * > SHA256SUMS)
gpg --batch --local-user "$APT_SIGNING_FINGERPRINT" --armor --detach-sign --output out/SHA256SUMS.asc out/SHA256SUMS
gpg --verify out/SHA256SUMS.asc out/SHA256SUMS

gh release delete "$tag" --cleanup-tag -y 2>/dev/null || true
gh release create "$tag" out/* --title "Bitwarden Patched ${target^} $tag" --notes-file notes.md
