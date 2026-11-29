#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Build Aureon metapackages, the archive keyring, and the APT source package.
# Called from scripts/build-iso-inner.sh as root inside the builder container.
set -Eeuo pipefail

OUT="${1:?usage: build-packages.sh OUTDIR CACHEDIR}"
CACHE="${2:-/cache}"
# shellcheck source=/dev/null
source /src/VERSION

mkdir -p "$OUT" "$CACHE/secrets"
export GNUPGHOME="$CACHE/secrets/gnupg"
mkdir -p "$GNUPGHOME"
chmod 700 "$GNUPGHOME"

KEY_UID="Aureon Linux Archive Signing Key <archive@canyonlakelabs.com>"

# CI provides the long-lived key through a secret; local builds generate one.
if [[ -n "${AUREON_GPG_PRIVATE_KEY:-}" ]]; then
    printf '%s' "$AUREON_GPG_PRIVATE_KEY" | gpg --batch --import >/dev/null 2>&1 || true
fi

if ! gpg --batch --list-secret-keys "$KEY_UID" >/dev/null 2>&1; then
    echo "==> Generating Aureon archive signing key (kept outside the repo)"
    gpg --batch --passphrase '' --quick-generate-key "$KEY_UID" rsa4096 sign 3y
fi

KEYID=$(gpg --batch --list-secret-keys --with-colons "$KEY_UID" | awk -F: '/^sec:/{print $5; exit}')
[[ -n "$KEYID" ]] || { echo "error: could not determine signing key id" >&2; exit 1; }

gpg --batch --yes --armor --export "$KEYID" > "$OUT/aureon-archive-keyring.asc"
gpg --batch --yes --export "$KEYID" > "$OUT/aureon-archive-keyring.gpg"
printf '%s\n' "$KEYID" > "$CACHE/secrets/keyid"

build_deb() {
    local name="$1" version="$2" arch="$3" depends="$4" desc="$5" section="$6"
    local dir="$OUT/build-$name"
    rm -rf "$dir"
    mkdir -p "$dir/DEBIAN"
    cat > "$dir/DEBIAN/control" <<EOF
Package: $name
Version: $version
Architecture: $arch
Maintainer: Canyon Lake Labs <support@canyonlakelabs.com>
Installed-Size: 1
Section: $section
Priority: optional
Homepage: https://canyonlakelabs.com/aureon
Depends: $depends
Description: $desc
 Part of Aureon Linux, an independent Debian-based distribution
 maintained by Canyon Lake Labs.
EOF
    dpkg-deb --root-owner-group --build "$dir" "$OUT/${name}_${version}_${arch}.deb" >/dev/null
    rm -rf "$dir"
    echo "    ${name}_${version}_${arch}.deb"
}

echo "==> Building keyring package"
KR="$OUT/build-aureon-archive-keyring"
rm -rf "$KR"
mkdir -p "$KR/DEBIAN" "$KR/usr/share/keyrings" "$KR/usr/share/doc/aureon-archive-keyring"
cat > "$KR/DEBIAN/control" <<EOF
Package: aureon-archive-keyring
Version: $AUREON_VERSION
Architecture: all
Maintainer: Canyon Lake Labs <support@canyonlakelabs.com>
Installed-Size: 8
Section: misc
Priority: important
Homepage: https://canyonlakelabs.com/aureon
Description: GnuPG keyring for the Aureon Linux package archive
 Installs the public key used to verify the signed Aureon APT repository.
EOF
install -m644 "$OUT/aureon-archive-keyring.gpg" "$KR/usr/share/keyrings/aureon-archive-keyring.gpg"
cat > "$KR/usr/share/doc/aureon-archive-keyring/copyright" <<'EOF'
Aureon Linux archive signing key
Copyright (c) 2026 Canyon Lake Labs

This package contains only the public half of the Aureon archive signing key.
It is distributed so that APT can verify repository metadata. The private key
is never shipped and never committed to source control.
EOF
dpkg-deb --root-owner-group --build "$KR" "$OUT/aureon-archive-keyring_${AUREON_VERSION}_all.deb" >/dev/null
rm -rf "$KR"

echo "==> Building metapackages"
build_deb aureon-base "$AUREON_VERSION" all \
  "linux-image-amd64, firmware-linux-free, firmware-iwlwifi, firmware-realtek, firmware-atheros, firmware-brcm80211, firmware-mediatek, firmware-misc-nonfree, wpasupplicant, iw, wireless-regdb, network-manager, pipewire, wireplumber, pipewire-pulse, apparmor, ufw, flatpak, sudo, pkexec, ca-certificates, grub2-common" \
  "Aureon Linux base system metapackage" metapackages
build_deb aureon-desktop "$AUREON_VERSION" all \
  "aureon-base, kde-plasma-desktop, plasma-workspace, sddm, kwin-wayland, plasma-nm, plasma-pa, dolphin, konsole, xdg-desktop-portal-kde, breeze" \
  "Aureon Linux KDE Plasma desktop metapackage" metapackages
build_deb aureon-gaming "$AUREON_VERSION" all \
  "mangohud, gamemode, goverlay, vulkan-tools, mesa-vulkan-drivers, wine, lutris, obs-studio, dxvk, vkbasalt, libvkd3d1" \
  "Aureon Linux gaming stack metapackage" metapackages
build_deb aureon-nvidia "$AUREON_VERSION" all \
  "nvidia-driver, nvidia-smi, nvidia-settings" \
  "NVIDIA proprietary driver metapackage (accepts the NVIDIA EULA)" metapackages
build_deb aureon-profile-minimal "$AUREON_VERSION" all \
  "aureon-base, aureon-desktop, aureon-tools, aureon-software-center, aureon-update-manager, aureon-theme-manager, aureon-themes, firefox-esr" \
  "Aureon Linux Minimal profile metapackage" metapackages
build_deb aureon-profile-standard "$AUREON_VERSION" all \
  "aureon-profile-minimal, aureon-welcome, aureon-control-center, aureon-theme-manager, aureon-themes, aureon-accounts, aureon-hardware-center, aureon-laptop-manager, aureon-network-manager, aureon-backup, aureon-recovery, aureon-system-cleaner, aureon-terminal" \
  "Aureon Linux Standard profile metapackage" metapackages
build_deb aureon-profile-gaming "$AUREON_VERSION" all \
  "aureon-profile-standard, aureon-gaming, aureon-gaming-center" \
  "Aureon Linux Gaming profile metapackage" metapackages
build_deb aureon-lowresource "$AUREON_VERSION" all \
  "aureon-base, plasma-desktop, kwin-x11, sddm" \
  "Aureon Linux low-resource profile metapackage" metapackages

echo "==> Building aureon-repo package"
RP="$OUT/build-aureon-repo"
rm -rf "$RP"
mkdir -p "$RP/DEBIAN" "$RP/etc/apt/sources.list.d" "$RP/etc/apt/preferences.d" "$RP/usr/share/doc/aureon-repo"
cat > "$RP/DEBIAN/control" <<EOF
Package: aureon-repo
Version: $AUREON_REPO_VERSION
Architecture: all
Maintainer: Canyon Lake Labs <support@canyonlakelabs.com>
Installed-Size: 4
Section: misc
Priority: optional
Homepage: https://canyonlakelabs.com/aureon
Depends: aureon-archive-keyring
Description: Aureon Linux package repository configuration
 Adds the signed Aureon APT repository and package pinning policy.
EOF
cat > "$RP/etc/apt/sources.list.d/aureon.sources" <<EOF
Types: deb
URIs: $AUREON_REPO_URL $AUREON_REPO_CDN_URL $AUREON_REPO_MIRROR_URL
Suites: stable
Components: main
Architectures: amd64
Signed-By: /usr/share/keyrings/aureon-archive-keyring.gpg
Enabled: yes
EOF
cat > "$RP/etc/apt/preferences.d/aureon" <<'EOF'
Explanation: Prefer Debian for shared packages; Aureon packages are additive.
Package: *
Pin: origin "canyon-lake-labs.github.io"
Pin-Priority: 500

Explanation: Fallback CDN mirror of the same signed Aureon archive.
Package: *
Pin: origin "cdn.jsdelivr.net"
Pin-Priority: 500

Explanation: Canyon Lake Labs Cloudflare CDN mirror of the same signed archive.
Package: *
Pin: origin "aureon-cdn.canyonlakelabs.com"
Pin-Priority: 500
EOF
cat > "$RP/usr/share/doc/aureon-repo/README" <<'EOF'
The Aureon repository is signed and additive. It never replaces Debian
packages with forks. If the repository is unreachable, APT continues to work
with Debian mirrors.
EOF
dpkg-deb --root-owner-group --build "$RP" "$OUT/aureon-repo_${AUREON_REPO_VERSION}_all.deb" >/dev/null
rm -rf "$RP"

echo "==> Built packages:"
ls -1 "$OUT"/*.deb
