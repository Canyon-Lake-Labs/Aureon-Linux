#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Aureon Linux Server — in-container ISO build (root, disposable container).
set -Eeuo pipefail

export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 LANG=C.UTF-8

SRC=/src
OUT=/out
CACHE=/cache
WORK=/work
# shellcheck source=/dev/null
source "$SRC/VERSION"

MIRROR="${AUREON_MIRROR:-https://mirror.rackspace.com/debian}"
SECURITY="http://security.debian.org/debian-security"
ROOT="$WORK/rootfs"
ISOROOT="$WORK/iso"
DEBS="$WORK/debs"
S="$SRC/config/server"
ISO_NAME="aureon-server-${AUREON_VERSION_DISPLAY}-${AUREON_CODENAME_LOWER}-amd64.iso"
VOLID="AUREON_SERVER"

mkdir -p "$OUT"
exec > >(tee -a "$OUT/build-server.log") 2>&1

log()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m[error]\033[0m %s\n' "$*" >&2; exit 1; }
cleanup_mounts() {
    for m in var/cache/apt/archives run sys proc dev/pts dev; do
        mountpoint -q "$ROOT/$m" && umount -lf "$ROOT/$m" || true
    done
}
trap 'cleanup_mounts; die "build failed at line $LINENO"' ERR

log "Aureon Server $AUREON_VERSION ($AUREON_CODENAME) build"
rm -rf "$WORK"
mkdir -p "$WORK" "$DEBS" "$CACHE/apt/partial" "$CACHE/debootstrap" "$CACHE/secrets"

log "Static checks on server sources"
bash -n "$SRC/scripts/build-server-iso.sh" "$SRC/scripts/build-server-inner.sh" "$S/bin/aureon-live-console"
export PYTHONDONTWRITEBYTECODE=1   # /src is mounted read-only
for f in aureon-server-install aureon-server-update; do
    python3 -c 'import sys; compile(open(sys.argv[1]).read(), sys.argv[1], "exec")' "$S/bin/$f"
done
python3 -m unittest "$SRC/tests/test_server_install.py"

log "Archive keyring (public key only goes into the image)"
bash "$SRC/packages/build-packages.sh" "$DEBS" "$CACHE" >/dev/null
[[ -s "$DEBS/aureon-archive-keyring.gpg" ]] || die "archive keyring not produced"

log "Bootstrapping Debian $AUREON_DEBIAN_SUITE ($AUREON_ARCH)"
debootstrap --arch="$AUREON_ARCH" --variant=minbase \
    --components=main,contrib,non-free,non-free-firmware \
    --include=apt,ca-certificates,gnupg,systemd,systemd-sysv,dbus,locales \
    --cache-dir="$CACHE/debootstrap" "$AUREON_DEBIAN_SUITE" "$ROOT" "$MIRROR"

cat > "$ROOT/etc/apt/sources.list" <<EOT
deb $MIRROR $AUREON_DEBIAN_SUITE main contrib non-free non-free-firmware
deb $MIRROR $AUREON_DEBIAN_SUITE-updates main contrib non-free non-free-firmware
deb $SECURITY $AUREON_DEBIAN_SUITE-security main contrib non-free non-free-firmware
EOT
cat > "$ROOT/etc/apt/apt.conf.d/99aureon-build" <<'EOT'
APT::Install-Recommends "false";
APT::Install-Suggests "false";
Acquire::Retries "5";
DPkg::Options { "--force-confdef"; "--force-confold"; };
EOT
printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"; chmod +x "$ROOT/usr/sbin/policy-rc.d"
cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
mkdir -p "$ROOT/dev" "$ROOT/proc" "$ROOT/sys" "$ROOT/run" "$ROOT/var/cache/apt/archives"
mount --bind /dev "$ROOT/dev"; mount --bind /dev/pts "$ROOT/dev/pts"
mount -t proc proc "$ROOT/proc"; mount -t sysfs sysfs "$ROOT/sys"
mount -t tmpfs tmpfs "$ROOT/run"; mount --bind "$CACHE/apt" "$ROOT/var/cache/apt/archives"
chroot "$ROOT" apt-get update -qq

log "Validating package manifest against $AUREON_DEBIAN_SUITE"
mapfile -t PACKAGES < <(sed -e 's/#.*//' -e 's/[[:space:]]//g' "$SRC/iso/packages.server.list" | grep -v '^$')
missing=()
for p in "${PACKAGES[@]}"; do
    chroot "$ROOT" apt-cache show "$p" >/dev/null 2>&1 || missing+=("$p")
done
if ((${#missing[@]})); then
    printf '  missing: %s\n' "${missing[@]}" >&2
    die "${#missing[@]} package(s) not available in Debian $AUREON_DEBIAN_SUITE"
fi
log "All ${#PACKAGES[@]} packages available; installing"
chroot "$ROOT" apt-get install -y --no-install-recommends "${PACKAGES[@]}" | tee "$WORK/apt-install.log"

log "Applying Aureon Server configuration"
install -Dm644 /dev/stdin "$ROOT/etc/os-release" <<EOT
PRETTY_NAME="Aureon Linux Server $AUREON_VERSION ($AUREON_CODENAME)"
NAME="$AUREON_NAME"
VERSION_ID="$AUREON_VERSION"
VERSION="$AUREON_VERSION ($AUREON_CODENAME)"
VARIANT="Server"
VARIANT_ID=server
VERSION_CODENAME=$AUREON_DEBIAN_SUITE
ID=$AUREON_ID
ID_LIKE=debian
HOME_URL="$AUREON_HOME"
SUPPORT_URL="$AUREON_SUPPORT"
EOT
sed -e "s/@VERSION@/$AUREON_VERSION/" -e "s/@CODENAME@/$AUREON_CODENAME/" "$S/branding/issue" > "$WORK/issue"
install -Dm644 "$WORK/issue" "$ROOT/etc/issue"
install -Dm644 "$WORK/issue" "$ROOT/etc/issue.net"
install -Dm644 "$S/branding/ascii-server.txt" "$ROOT/usr/share/aureon/ascii-server.txt"
install -Dm644 "$SRC/LICENSE" "$ROOT/usr/share/doc/aureon-server/LICENSE"
install -Dm644 "$SRC/NOTICE.md" "$ROOT/usr/share/doc/aureon-server/NOTICE.md"
printf 'aureon-live\n' > "$ROOT/etc/hostname"
printf '127.0.0.1 localhost\n127.0.1.1 aureon-live\n::1 localhost ip6-localhost ip6-loopback\n' > "$ROOT/etc/hosts"

# tools
install -Dm755 "$S/bin/aureon-server-update"  "$ROOT/usr/bin/aureon-server-update"
install -Dm755 "$S/bin/aureon-live-console"   "$ROOT/usr/bin/aureon-live-console"
install -Dm755 "$S/bin/aureon-server-install" "$ROOT/usr/sbin/aureon-server-install"
install -Dm644 "$S/boot/default-grub"         "$ROOT/usr/share/aureon-server/default-grub"
install -Dm644 "$S/boot/theme/theme.txt"      "$ROOT/boot/grub/themes/aureon-server/theme.txt"
cp -a "$S/etc/." "$ROOT/etc/"
for u in aureon-server-update-check.service aureon-server-update-check.timer aureon-server-firstboot.service; do
    install -Dm644 "$S/systemd/$u" "$ROOT/etc/systemd/system/$u"
done

# signed Aureon APT source (three mirrors); only the PUBLIC key is shipped
install -Dm644 "$DEBS/aureon-archive-keyring.gpg" "$ROOT/usr/share/keyrings/aureon-archive-keyring.gpg"
cat > "$ROOT/etc/apt/sources.list.d/aureon.sources" <<EOT
Types: deb
URIs: $AUREON_REPO_URL $AUREON_REPO_CDN_URL $AUREON_REPO_MIRROR_URL
Suites: stable
Components: main
Architectures: amd64
Signed-By: /usr/share/keyrings/aureon-archive-keyring.gpg
Enabled: yes
EOT

# Live console: no autologin; tty1 and ttyS0 run the install menu, never a shell.
install -Dm644 "$S/systemd/live/getty-live.conf" "$ROOT/etc/systemd/system/getty@tty1.service.d/aureon-live.conf"
sed 's/%I \$TERM/--keep-baud 115200,57600,38400,9600 %I $TERM/' "$S/systemd/live/getty-live.conf" \
    > "$WORK/serial-live.conf"
install -Dm644 "$WORK/serial-live.conf" "$ROOT/etc/systemd/system/serial-getty@ttyS0.service.d/aureon-live.conf"
chroot "$ROOT" systemctl enable serial-getty@ttyS0.service

# SSH and Cockpit stay OFF until the installer enables them for the target.
chroot "$ROOT" systemctl disable ssh.service ssh.socket cockpit.socket fail2ban.service 2>/dev/null || true
chroot "$ROOT" systemctl mask ssh.service ssh.socket cockpit.socket 2>/dev/null || true
chroot "$ROOT" systemctl enable NetworkManager.service
# The installer unmasks what the operator chooses; masks are only for the live medium.
install -Dm644 /dev/stdin "$ROOT/usr/share/aureon-server/README.live" <<'EOT'
Live medium: ssh.service/ssh.socket/cockpit.socket are masked in this squashfs.
aureon-server-install removes those masks on the target (see docs/server-install.md).
EOT

# Locked accounts: no usable password on any account in the live image.
chroot "$ROOT" passwd -l root
awk -F: '$2 == "" { print "EMPTY PASSWORD: " $1; bad=1 } END { exit bad }' "$ROOT/etc/shadow" \
    || die "an account with an empty password exists in the image"
! grep -rqsE '^ExecStart=.*--autologin' "$ROOT/etc/systemd" || die "autologin found in live image"
! find "$ROOT/etc/ssh" "$ROOT/root" "$ROOT/home" -name 'authorized_keys' 2>/dev/null | grep -q . \
    || die "authorized_keys present in image"

# GRUB theme fonts for the installed system (text theme; generated, no binaries in git)
T="$ROOT/boot/grub/themes/aureon-server"
FD=/usr/share/fonts/truetype/dejavu
for spec in "DejaVuSans-Bold.ttf:24" "DejaVuSansMono.ttf:14" "DejaVuSans.ttf:18" "DejaVuSans.ttf:14"; do
    f="${spec%%:*}"; sz="${spec##*:}"
    chroot "$ROOT" grub-mkfont -s "$sz" -o "/boot/grub/themes/aureon-server/${f%.ttf}-$sz.pf2" "$FD/$f"
done

log "Rebuilding initramfs"
chroot "$ROOT" update-initramfs -u -k all 2>&1 | tail -5
KERNEL=$(ls "$ROOT/boot"/vmlinuz-* | sort -V | tail -1)
INITRD=$(ls "$ROOT/boot"/initrd.img-* | sort -V | tail -1)
[[ -n "$KERNEL" && -n "$INITRD" ]] || die "kernel or initramfs not found"

chroot "$ROOT" dpkg-query -W -f='${Package}\t${Version}\n' > "$OUT/aureon-server-${AUREON_VERSION}-packages.txt"
rm -f "$ROOT/usr/sbin/policy-rc.d" "$ROOT/etc/resolv.conf" "$ROOT/etc/machine-id"
chroot "$ROOT" apt-get clean
cleanup_mounts

log "Creating squashfs"
mksquashfs "$ROOT" "$WORK/filesystem.squashfs" -comp zstd -Xcompression-level 19 -b 1M -noappend \
    -e proc/* -e sys/* -e dev/* -e run/* -e tmp/* -e var/lib/apt/lists/* 2>&1 | tail -3

log "Assembling ISO tree"
mkdir -p "$ISOROOT/live" "$ISOROOT/boot/grub" "$ISOROOT/.disk"
cp "$KERNEL" "$ISOROOT/live/vmlinuz"
cp "$INITRD" "$ISOROOT/live/initrd.img"
cp "$WORK/filesystem.squashfs" "$ISOROOT/live/filesystem.squashfs"
cp "$S/boot/grub.cfg" "$ISOROOT/boot/grub/grub.cfg"
cp "$SRC/LICENSE" "$SRC/NOTICE.md" "$ISOROOT/"
printf 'Aureon Linux Server %s (%s)\n' "$AUREON_VERSION" "$AUREON_CODENAME" > "$ISOROOT/.disk/info"

log "Building hybrid BIOS/UEFI ISO"
grub-mkrescue -o "$OUT/$ISO_NAME" "$ISOROOT" \
    --modules="part_gpt part_msdos fat ext2 normal linux search search_label serial terminal" \
    -- -volid "$VOLID" 2>&1 | tail -5
( cd "$OUT" && sha256sum "$ISO_NAME" > "$ISO_NAME.sha256" && cat "$ISO_NAME.sha256" )
xorriso -indev "$OUT/$ISO_NAME" -pvd_info 2>/dev/null | grep -E 'Volume id|Volume size' || true
log "Build complete (build only: boot and install testing is a separate manual step, see docs/server-test-plan.md)"
