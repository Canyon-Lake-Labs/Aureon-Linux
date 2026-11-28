#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Generate and sign APT repository metadata for the Aureon package archive.
#
#   make-repo.sh <deb-dir> <repo-dir> [suite]
#
# Output is a valid flat APT repository:
#   repo/dists/stable/Release{,.gpg}, InRelease
#   repo/dists/stable/main/binary-amd64/Packages{,.gz}
#   repo/pool/main/*.deb
#   repo/aureon-archive-keyring.gpg
#
# The signing key is read from $GNUPGHOME (set by the build environment).
set -Eeuo pipefail

DEBS="${1:?usage: make-repo.sh DEBDIR REPODIR [suite]}"
REPO="${2:?usage: make-repo.sh DEBDIR REPODIR [suite]}"
SUITE="${3:-stable}"

# shellcheck source=/dev/null
source /src/VERSION
export GNUPGHOME="${GNUPGHOME:-/cache/secrets/gnupg}"

KEYID=$(gpg --batch --list-secret-keys --with-colons 2>/dev/null | awk -F: '/^sec:/{print $5; exit}')
[[ -n "$KEYID" ]] || { echo "error: no signing key in $GNUPGHOME" >&2; exit 1; }

rm -rf "$REPO"
mkdir -p "$REPO/pool/main" "$REPO/dists/$SUITE/main/binary-amd64"

shopt -s nullglob
debs=("$DEBS"/*.deb)
((${#debs[@]})) || { echo "error: no .deb files in $DEBS" >&2; exit 1; }
cp "${debs[@]}" "$REPO/pool/main/"

cd "$REPO"
apt-ftparchive packages pool > dists/$SUITE/main/binary-amd64/Packages
gzip -9 -k -f dists/$SUITE/main/binary-amd64/Packages
apt-ftparchive contents pool > /dev/null 2>&1 || true

cat > /tmp/aureon-apt-release.conf <<EOF
APT::FTPArchive::Release::Origin "Aureon Linux";
APT::FTPArchive::Release::Label "Aureon Linux";
APT::FTPArchive::Release::Suite "$SUITE";
APT::FTPArchive::Release::Codename "$AUREON_CODENAME_LOWER";
APT::FTPArchive::Release::Version "$AUREON_VERSION";
APT::FTPArchive::Release::Architectures "amd64";
APT::FTPArchive::Release::Components "main";
APT::FTPArchive::Release::Description "Aureon Linux $AUREON_VERSION ($AUREON_CODENAME) package archive";
EOF
apt-ftparchive -c /tmp/aureon-apt-release.conf release "dists/$SUITE" > "dists/$SUITE/Release"

gpg --batch --yes --armor --detach-sign --output "dists/$SUITE/Release.gpg" "dists/$SUITE/Release"
gpg --batch --yes --clearsign --output "dists/$SUITE/InRelease" "dists/$SUITE/Release"

gpg --batch --yes --export "$KEYID" > aureon-archive-keyring.gpg
gpg --batch --yes --armor --export "$KEYID" > aureon-archive-keyring.asc

echo "Repository ready: $REPO"
find "$REPO" -maxdepth 4 -type f | sort | sed "s|$REPO|  |"
