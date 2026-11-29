#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Aureon Linux — in-container ISO build.
# Runs as root inside the disposable aureon-builder container.
set -Eeuo pipefail

export DEBIAN_FRONTEND=noninteractive
export LC_ALL=C.UTF-8
export LANG=C.UTF-8

SRC=/src
SOFTWARE=/software
OUT=/out
CACHE=/cache
WORK=/work

# shellcheck source=/dev/null
source "$SRC/VERSION"

MIRROR="${AUREON_MIRROR:-https://mirror.rackspace.com/debian}"
SECURITY="http://security.debian.org/debian-security"
ROOT="$WORK/rootfs"
ISOROOT="$WORK/iso"
ASSETS="$WORK/assets"
DEBS="$WORK/debs"
REPO="$WORK/repo"
ISO_NAME="aureon-linux-${AUREON_VERSION_DISPLAY}-${AUREON_CODENAME_LOWER}-amd64.iso"

mkdir -p "$OUT"
exec > >(tee -a "$OUT/build.log") 2>&1

log()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[warn]\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m[error]\033[0m %s\n' "$*" >&2; exit 1; }
trap 'die "build failed at line $LINENO"' ERR

log "Aureon Linux $AUREON_VERSION ($AUREON_CODENAME) ISO build"
date -u +"started: %Y-%m-%dT%H:%M:%SZ"
uname -a

rm -rf "$WORK"
mkdir -p "$WORK" "$ASSETS" "$DEBS" "$REPO" "$CACHE/apt/partial" "$CACHE/apt/lists" "$CACHE/debootstrap"

# The software repo is mounted read-only; build and test a writable copy.
cp -a /software "$WORK/software"
SOFTWARE="$WORK/software"

log "Running Aureon software test suite"
TESTHOME=$(mktemp -d)
( cd "$SOFTWARE" && HOME="$TESTHOME" QT_QPA_PLATFORM=offscreen \
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider )
rm -rf "$TESTHOME"

########################################################################
# 1. Visual assets
########################################################################
log "Generating visual assets"
python3 "$SRC/config/branding/generate-assets-v2.py" --out "$ASSETS"

# Plymouth bar textures are tiny and generated here so the theme stays
# self-contained without committing binaries to git.
python3 - "$ASSETS" <<'PY'
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out = Path(sys.argv[1]) / "plymouth"
out.mkdir(parents=True, exist_ok=True)
bg = Image.new("RGBA", (360, 6), (36, 50, 68, 255))
fg = Image.new("RGBA", (96, 6), (0, 0, 0, 0))
d = ImageDraw.Draw(fg)
d.rounded_rectangle((0, 0, 95, 5), radius=3, fill=(56, 225, 255, 255))
bg.save(out / "bar-bg.png")
fg.save(out / "bar-fg.png")
PY

########################################################################
# 2. Build Aureon packages (software repo + metapackages + keyring)
########################################################################
log "Building Aureon .deb packages"
if [[ -x "$SOFTWARE/packages/build-debs.sh" ]]; then
    THEMES_SRC="$SRC/config/aureon/themes" "$SOFTWARE/packages/build-debs.sh" "$DEBS"
else
    warn "software/packages/build-debs.sh missing — ISO will not include Aureon apps"
fi

bash "$SRC/packages/build-packages.sh" "$DEBS" "$CACHE"
bash "$SRC/repository/make-repo.sh" "$DEBS" "$REPO" stable

########################################################################
# 3. Bootstrap Debian root filesystem
########################################################################
log "Bootstrapping Debian $AUREON_DEBIAN_SUITE ($AUREON_ARCH)"
debootstrap \
    --arch="$AUREON_ARCH" \
    --variant=minbase \
    --components=main,contrib,non-free,non-free-firmware \
    --include=apt,ca-certificates,gnupg,systemd,systemd-sysv,dbus,locales \
    --cache-dir="$CACHE/debootstrap" \
    "$AUREON_DEBIAN_SUITE" "$ROOT" "$MIRROR"

# APT configuration inside the target
cat > "$ROOT/etc/apt/sources.list" <<EOF
deb $MIRROR $AUREON_DEBIAN_SUITE main contrib non-free non-free-firmware
deb $MIRROR $AUREON_DEBIAN_SUITE-updates main contrib non-free non-free-firmware
deb $SECURITY $AUREON_DEBIAN_SUITE-security main contrib non-free non-free-firmware
EOF

mkdir -p "$ROOT/etc/apt/apt.conf.d" "$ROOT/etc/apt/preferences.d"
cat > "$ROOT/etc/apt/apt.conf.d/99aureon-build" <<EOF
APT::Install-Recommends "true";
APT::Install-Suggests "false";
Acquire::Retries "5";
Acquire::http::Timeout "30";
Acquire::https::Timeout "30";
DPkg::Options { "--force-confdef"; "--force-confold"; };
EOF

# Do not start services while building.
printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"
chmod +x "$ROOT/usr/sbin/policy-rc.d"

cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
mkdir -p "$ROOT/dev" "$ROOT/proc" "$ROOT/sys" "$ROOT/run"
mount --bind /dev "$ROOT/dev"
mount --bind /dev/pts "$ROOT/dev/pts"
mount -t proc proc "$ROOT/proc"
mount -t sysfs sysfs "$ROOT/sys"
mount -t tmpfs tmpfs "$ROOT/run"
mkdir -p "$ROOT/var/cache/apt/archives"
mount --bind "$CACHE/apt" "$ROOT/var/cache/apt/archives"

cleanup_mounts() {
    for m in var/cache/apt/archives run sys proc dev/pts dev; do
        mountpoint -q "$ROOT/$m" && umount -lf "$ROOT/$m" || true
    done
}
trap 'cleanup_mounts; die "build failed at line $LINENO"' ERR

# Architecture enablement for Steam / Wine 32-bit (install on demand later).
chroot "$ROOT" dpkg --add-architecture i386
chroot "$ROOT" apt-get update -qq

########################################################################
# 4. Package validation + installation
########################################################################
log "Validating package manifest"
mapfile -t PACKAGES < <(sed -e 's/#.*//' -e 's/[[:space:]]//g' "$SRC/iso/packages.list" | grep -v '^$')
missing=()
for p in "${PACKAGES[@]}"; do
    if ! chroot "$ROOT" apt-cache show "$p" >/dev/null 2>&1; then
        missing+=("$p")
    fi
done
if ((${#missing[@]})); then
    printf 'missing packages:\n' >&2
    printf '  %s\n' "${missing[@]}" >&2
    die "${#missing[@]} package(s) not available in Debian $AUREON_DEBIAN_SUITE"
fi
log "All ${#PACKAGES[@]} packages are available"

log "Installing system packages (this is the long step)"
chroot "$ROOT" apt-get install -y --no-install-recommends \
    "${PACKAGES[@]}" 2>&1 | tee "$WORK/apt-install.log"

########################################################################
# 5. Overlay: branding, KDE, boot, security, installer
########################################################################
log "Applying Aureon branding and configuration"

# ---- identity ----
install -Dm644 "$SRC/config/branding/os-release"  "$ROOT/etc/os-release"
install -Dm644 "$SRC/config/branding/lsb-release" "$ROOT/etc/lsb-release"
install -Dm644 "$SRC/config/branding/issue"       "$ROOT/etc/issue"
install -Dm644 "$SRC/config/branding/issue"       "$ROOT/etc/issue.net"
install -Dm644 "$SRC/config/branding/ascii-logo.txt" "$ROOT/usr/share/aureon/ascii-logo.txt"
install -Dm644 "$SRC/config/branding/hostname-convention.txt" "$ROOT/usr/share/aureon/hostname-convention.txt"
printf 'aureon-live\n' > "$ROOT/etc/hostname"
cat > "$ROOT/etc/hosts" <<'EOF'
127.0.0.1   localhost
127.0.1.1   aureon-live
::1         localhost ip6-localhost ip6-loopback
ff02::1     ip6-allnodes
ff02::2     ip6-allrouters
EOF

install -d "$ROOT/usr/share/aureon/branding"
cp -a "$SRC/config/branding/logo/." "$ROOT/usr/share/aureon/branding/"

# Licensing notices must travel with the distributed Work.
install -Dm644 "$SRC/LICENSE" "$ROOT/usr/share/doc/aureon-linux/LICENSE"
install -Dm644 "$SRC/NOTICE.md" "$ROOT/usr/share/doc/aureon-linux/NOTICE.md"
install -Dm644 "$SRC/TRADEMARK.md" "$ROOT/usr/share/doc/aureon-linux/TRADEMARK.md"
cp "$ASSETS/logo/aureon-mark.png" "$ROOT/usr/share/aureon/branding/aureon-mark.png"

# Distro logo exposed to tools that look for one
install -Dm644 "$ASSETS/logo/aureon-mark.png" "$ROOT/usr/share/pixmaps/aureon-mark.png"
install -Dm644 "$ASSETS/logo/aureon-mark.png" "$ROOT/usr/share/icons/hicolor/256x256/apps/aureon-mark.png"

# ---- wallpapers (KDE wallpaper packages) ----
declare -A WALLS=(
    [aureon-delfino]="aureon-delfino.png|Aureon Delfino|The default Delfino lake at first light"
    [aureon-aurora]="aureon-aurora.png|Aureon Aurora|An Aurora night sky"
    [aureon-aurora-light]="aureon-aurora-light.png|Aureon Aurora Light|A bright arctic morning"
    [aureon-nebula]="aureon-nebula.png|Aureon Nebula|Plasma clouds over the observatory"
    [aureon-quantum]="aureon-quantum.png|Aureon Quantum|Orbital telemetry on obsidian"
    [aureon-minimal]="aureon-minimal.png|Aureon Minimal|Focused mark on deep space"
)
for id in "${!WALLS[@]}"; do
    IFS='|' read -r file name desc <<< "${WALLS[$id]}"
    d="$ROOT/usr/share/wallpapers/$id"
    install -d "$d/contents/images"
    install -m644 "$ASSETS/wallpapers/$file" "$d/contents/images/3840x2160.png"
    cat > "$d/metadata.json" <<EOF
{
  "KPlugin": {
    "Id": "$id",
    "Name": "$name",
    "Description": "$desc",
    "Authors": [{"Name": "Canyon Lake Labs"}],
    "License": "LicenseRef-CLL-2.0",
    "Version": "$AUREON_VERSION"
  }
}
EOF
done

# ---- icons: app icons + Aureon icon theme ----
install -d "$ROOT/usr/share/icons/hicolor/256x256/apps" "$ROOT/usr/share/icons/hicolor/64x64/apps"
for f in "$ASSETS"/icons/*.png; do
    install -m644 "$f" "$ROOT/usr/share/icons/hicolor/256x256/apps/$(basename "$f")"
done
for f in "$ASSETS"/icons/64/*.png; do
    install -m644 "$f" "$ROOT/usr/share/icons/hicolor/64x64/apps/$(basename "$f")"
done

ICONROOT="$ROOT/usr/share/icons/Aureon"
install -d "$ICONROOT/256x256/apps" "$ICONROOT/scalable/apps" "$ICONROOT/scalable/places"
for f in "$ASSETS"/icons/*.png; do install -m644 "$f" "$ICONROOT/256x256/apps/$(basename "$f")"; done
make_folder_icon() {
    local out="$1" accent="$2"
    python3 - "$out" "$accent" <<'PY'
import sys
from PIL import Image, ImageDraw
out, accent = sys.argv[1], sys.argv[2]
S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((46, 96, 466, 430), radius=34, fill=accent)
d.polygon([(46, 150), (256, 260), (466, 150), (466, 200), (256, 310), (46, 200)], fill=(255, 255, 255, 46))
d.rounded_rectangle((46, 96, 466, 170), radius=26, fill=accent)
img.save(out)
PY
}
make_folder_icon "$ICONROOT/scalable/places/folder.svg.png" "#0E8FA8"
cat > "$ICONROOT/index.theme" <<'EOF'
[Icon Theme]
Name=Aureon
Comment=Aureon Linux icon theme (Breeze-derived, Canyon Lake Labs accents)
Inherits=breeze,breeze-dark,hicolor
Example=folder

Directories=256x256/apps,scalable/apps,scalable/places
[256x256/apps]
Size=256
Context=Applications
Type=Fixed
[scalable/apps]
Size=256
Context=Applications
Type=Scalable
MinSize=16
MaxSize=512
[scalable/places]
Size=64
Context=Places
Type=Scalable
MinSize=16
MaxSize=512
EOF

# ---- cursors: derive a branded theme from Breeze (LGPL/CC-BY-SA) ----
if [[ -d "$ROOT/usr/share/icons/breeze_cursors" ]]; then
    cp -a "$ROOT/usr/share/icons/breeze_cursors" "$ROOT/usr/share/icons/Aureon"
    # Recolour the scalable (Wayland) cursors; X11 binaries stay Breeze-shaped.
    if [[ -d "$ROOT/usr/share/icons/Aureon/cursors_scalable" ]]; then
        find "$ROOT/usr/share/icons/Aureon/cursors_scalable" -name '*.svg' -print0 |
            xargs -0 sed -i -e 's/#3daee9/#38E1FF/gI' -e 's/#46a7ac/#38E1FF/gI' \
                              -e 's/#d4497f/#F0C674/gI' -e 's/#f67400/#F0C674/gI' || true
    fi
    cat > "$ROOT/usr/share/icons/Aureon/index.theme" <<'EOF'
[Icon Theme]
Name=Aureon
Comment=Aureon cursor theme, derived from KDE Breeze
Inherits=breeze_cursors
EOF
fi

# ---- sounds ----
if compgen -G "$ASSETS/sounds/*.wav" >/dev/null; then
    install -d "$ROOT/usr/share/sounds/Aureon/stereo"
    for w in "$ASSETS"/sounds/*.wav; do
        oggenc -Q -q 5 -o "$ROOT/usr/share/sounds/Aureon/stereo/$(basename "${w%.wav}").oga" "$w"
    done
    cat > "$ROOT/usr/share/sounds/Aureon/index.theme" <<'EOF'
[Sound Theme]
Name=Aureon
Comment=Aureon Linux system sounds
Inherits=freedesktop
Directories=stereo

[stereo]
OutputProfile=stereo
EOF
fi

# ---- Plasma look-and-feel, color schemes, SDDM, splash ----
install -d "$ROOT/usr/share/color-schemes" "$ROOT/usr/share/plasma/look-and-feel" \
          "$ROOT/usr/share/sddm/themes"
cp -a "$SRC/config/kde/color-schemes/." "$ROOT/usr/share/color-schemes/"
cp -a "$SRC/config/kde/look-and-feel/." "$ROOT/usr/share/plasma/look-and-feel/"

# ---- Delfino desktop experiences / themes ----
if [[ -d "$SRC/config/aureon/themes" ]]; then
    install -d "$ROOT/usr/share/aureon/themes" "$ROOT/usr/share/plasma/desktoptheme"               "$ROOT/usr/share/sounds"
    for theme_dir in "$SRC"/config/aureon/themes/*/; do
        [[ -f "$theme_dir/theme.json" ]] || continue
        id="$(basename "$theme_dir")"
        install -d "$ROOT/usr/share/aureon/themes/$id"
        cp -a "$theme_dir/." "$ROOT/usr/share/aureon/themes/$id/"
        if [[ -d "$theme_dir/colors" ]]; then
            cp -a "$theme_dir/colors/." "$ROOT/usr/share/color-schemes/"
        fi
        if [[ -d "$theme_dir/plasma/desktoptheme" ]]; then
            cp -a "$theme_dir/plasma/desktoptheme/." "$ROOT/usr/share/plasma/desktoptheme/"
        fi
        if [[ -d "$theme_dir/sounds" ]]; then
            cp -a "$theme_dir/sounds/." "$ROOT/usr/share/sounds/"
        fi
    done
    # The generator and its bytecode are build-time tools, not runtime data.
    rm -rf "$ROOT/usr/share/aureon/themes/tools"
fi

# Splash artwork (the QML references images/background.png and images/logo.png)
SPLASH="$ROOT/usr/share/plasma/look-and-feel/com.canyonlakelabs.aureon/contents/splash"
install -d "$SPLASH/images"
install -m644 "$ASSETS/wallpapers/aureon-aurora.png" "$SPLASH/images/background.png"
install -m644 "$ASSETS/logo/aureon-mark.png" "$SPLASH/images/logo.png"

install -d "$ROOT/usr/share/sddm/themes/aureon"
cp -a "$SRC/config/kde/sddm/." "$ROOT/usr/share/sddm/themes/aureon/"
install -m644 "$ASSETS/login/aureon-login.png" "$ROOT/usr/share/sddm/themes/aureon/background.png"
install -m644 "$ASSETS/logo/aureon-mark.png" "$ROOT/usr/share/sddm/themes/aureon/logo.png"

# SDDM config: live autologin (removed by the installer cleanup module)
install -d "$ROOT/etc/sddm.conf.d"
cat > "$ROOT/etc/sddm.conf.d/10-aureon.conf" <<'EOF'
[Theme]
Current=aureon
CursorTheme=Aureon

[General]
Numlock=on
HaltCommand=/usr/bin/systemctl poweroff
RebootCommand=/usr/bin/systemctl reboot

EOF

# Live-only autologin lives in a separate file so the installer can remove it
# without touching the theme configuration.
cat > "$ROOT/etc/sddm.conf.d/20-aureon-live.conf" <<'EOF'
[Autologin]
User=aureon
Session=plasma
Relogin=false
EOF

# Splash theme is part of the look-and-feel package; point KSplash at it.
install -d "$ROOT/etc/xdg"
cat > "$ROOT/etc/xdg/ksplashrc" <<'EOF'
[KSplash]
Theme=com.canyonlakelabs.aureon
Engine=QML
EOF

# ---- Fastfetch: plain Aureon ASCII mark and system config ----
install -Dm644 "$SRC/config/fastfetch/config.jsonc" "$ROOT/etc/fastfetch/config.jsonc"
install -Dm644 "$SRC/config/fastfetch/config.jsonc" "$ROOT/etc/skel/.config/fastfetch/config.jsonc"
install -d "$ROOT/etc/skel/.config/fastfetch"

# ---- Aureon system markers and first-login defaults ----
install -d "$ROOT/etc/aureon"
printf 'standard\n' > "$ROOT/etc/aureon/profile"
cat > "$ROOT/etc/aureon/README" <<'EOF'
Aureon installation profile marker.
Change it from Control Center or with: sudo aureon-helper profile-set standard
EOF

install -m755 "$SRC/config/kde/first-login/aureon-first-login" "$ROOT/usr/bin/aureon-first-login"
install -m644 "$SRC/config/kde/first-login/aureon-first-login.desktop" \
    "$ROOT/etc/xdg/autostart/aureon-first-login.desktop"

# ---- Konsole default profile (system-wide fallback) ----
install -d "$ROOT/usr/share/konsole"
install -m644 "$SRC/config/kde/skel/.local/share/konsole/Aureon.profile" \
    "$ROOT/usr/share/konsole/Aureon.profile"
install -m644 "$SRC/config/kde/konsole/AureonDark.colorscheme" \
    "$ROOT/usr/share/konsole/AureonDark.colorscheme"
install -Dm644 "$SRC/config/kde/konsole/konsolerc" "$ROOT/etc/xdg/konsolerc"

# ---- KDE skeleton for new users ----
install -d "$ROOT/etc/skel"
cp -a "$SRC/config/kde/skel/." "$ROOT/etc/skel/"
# Ensure correct permissions regardless of build umask
find "$ROOT/etc/skel" -type d -exec chmod 755 {} +
find "$ROOT/etc/skel" -type f -exec chmod 644 {} +

# ---- GRUB theme (installed system) ----
install -d "$ROOT/boot/grub/themes/aureon" "$ROOT/usr/share/grub/themes/aureon"
cp -a "$SRC/config/boot/grub/theme/." "$ROOT/boot/grub/themes/aureon/"
install -m644 "$ASSETS/grub/background.png" "$ROOT/boot/grub/themes/aureon/background.png"
cp -a "$ROOT/boot/grub/themes/aureon/." "$ROOT/usr/share/grub/themes/aureon/"
install -m644 "$SRC/config/boot/default-grub" "$ROOT/etc/default/grub"
install -Dm644 "$SRC/config/boot/default-grub" "$ROOT/usr/share/aureon/grub-defaults"

# Generate GRUB fonts
mkdir -p "$ROOT/boot/grub/themes/aureon"
grub-mkfont -s 24 -o "$ROOT/boot/grub/themes/aureon/DejaVuSansBold24.pf2" /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
grub-mkfont -s 18 -o "$ROOT/boot/grub/themes/aureon/DejaVuSans18.pf2" /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
grub-mkfont -s 14 -o "$ROOT/boot/grub/themes/aureon/DejaVuSans14.pf2" /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
grub-mkfont -s 14 -o "$ROOT/boot/grub/themes/aureon/DejaVuSansMono14.pf2" /usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf
cp -a "$ROOT/boot/grub/themes/aureon/." "$ROOT/usr/share/grub/themes/aureon/"

# ---- Plymouth ----
install -d "$ROOT/usr/share/plymouth/themes/aureon"
cp -a "$SRC/config/boot/plymouth/aureon/." "$ROOT/usr/share/plymouth/themes/aureon/"
install -m644 "$ASSETS/plymouth/logo.png" "$ROOT/usr/share/plymouth/themes/aureon/logo.png"
install -m644 "$ASSETS/plymouth/bar-bg.png" "$ROOT/usr/share/plymouth/themes/aureon/bar-bg.png"
install -m644 "$ASSETS/plymouth/bar-fg.png" "$ROOT/usr/share/plymouth/themes/aureon/bar-fg.png"
chroot "$ROOT" plymouth-set-default-theme aureon 2>/dev/null || \
    printf 'aureon\n' > "$ROOT/etc/plymouth/plymouthd.conf"

# ---- systemd units ----
install -d "$ROOT/etc/systemd/system" "$ROOT/etc/systemd/system/multi-user.target.wants"
for unit in "$SRC"/config/systemd/*.service "$SRC"/config/systemd/*.timer; do
    [[ -e "$unit" ]] || continue
    install -m644 "$unit" "$ROOT/etc/systemd/system/$(basename "$unit")"
done
# enable units that ship .wants symlinks in the repo layout
for unit in aureon-firstboot.service aureon-update-check.timer aureon-gaming-setup.service aureon-benchmark.timer; do
    [[ -f "$ROOT/etc/systemd/system/$unit" ]] || continue
    chroot "$ROOT" systemctl enable "$unit" >/dev/null 2>&1 || true
done

# ---- lightweight memory defaults ----
install -Dm644 "$SRC/config/system/zramswap" "$ROOT/etc/default/zramswap"
install -Dm644 "$SRC/config/system/earlyoom" "$ROOT/etc/default/earlyoom"

# ---- NetworkManager Wi-Fi defaults ----
install -d "$ROOT/etc/NetworkManager/conf.d"
install -m644 "$SRC/config/network/10-aureon-wifi.conf" "$ROOT/etc/NetworkManager/conf.d/10-aureon-wifi.conf"

# ---- security defaults ----
install -d "$ROOT/etc/ufw" "$ROOT/etc/apparmor.d" "$ROOT/etc/sysctl.d" \
          "$ROOT/etc/apt/apt.conf.d" "$ROOT/etc/polkit-1/rules.d" "$ROOT/etc/polkit-1/actions"
[[ -d "$SRC/config/security/etc" ]] && cp -a "$SRC/config/security/etc/." "$ROOT/etc/"
[[ -f "$SRC/config/security/sysctl-aureon.conf" ]] && \
    install -m644 "$SRC/config/security/sysctl-aureon.conf" "$ROOT/etc/sysctl.d/90-aureon.conf"

chroot "$ROOT" systemctl enable apparmor ufw >/dev/null 2>&1 || true
chroot "$ROOT" ufw --force reset >/dev/null 2>&1 || true
chroot "$ROOT" ufw default deny incoming >/dev/null 2>&1 || true
chroot "$ROOT" ufw default allow outgoing >/dev/null 2>&1 || true
chroot "$ROOT" ufw --force enable >/dev/null 2>&1 || true

# ---- local copy of the signed Aureon repository on the ISO ----
if [[ -d "$REPO" ]]; then
    install -d "$ROOT/usr/share/aureon/repo"
    cp -a "$REPO/." "$ROOT/usr/share/aureon/repo/"
fi

# ---- Calamares ----
install -d "$ROOT/etc/calamares"
cp -a "$SRC/config/installer/calamares/." "$ROOT/etc/calamares/"
install -d "$ROOT/etc/calamares/branding/aureon"
install -m644 "$ASSETS/installer/productLogo.png" "$ROOT/etc/calamares/branding/aureon/productLogo.png"
install -m644 "$ASSETS/installer/sidebar.png" "$ROOT/etc/calamares/branding/aureon/sidebar.png"
install -m644 "$ASSETS/logo/aureon-mark.png" "$ROOT/etc/calamares/branding/aureon/aureon-mark.png"

# Installer launcher: appears on the live desktop and in the menu.
install -d "$ROOT/usr/share/applications" "$ROOT/etc/xdg/autostart"
cat > "$ROOT/usr/share/applications/install-aureon.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Install Aureon Linux
Comment=Install Aureon Linux on this computer
Exec=/usr/bin/aureon-installer
Icon=aureon-mark
Terminal=false
Categories=System;
Keywords=install;installer;calamares;
EOF
cat > "$ROOT/usr/bin/aureon-installer" <<'EOF'
#!/bin/sh
# Launch Calamares from the live session with the privileges it needs.
if [ "$(id -u)" -eq 0 ]; then
    exec calamares
fi
# The live account has passwordless sudo but a locked password, so pkexec
# cannot authenticate there. Prefer sudo on the live medium.
if sudo -n true 2>/dev/null; then
    exec sudo -E calamares
fi
exec pkexec calamares
EOF
chmod 755 "$ROOT/usr/bin/aureon-installer"
cat > "$ROOT/etc/xdg/autostart/aureon-installer.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Aureon Installer
Exec=/usr/bin/aureon-install-if-requested
OnlyShowIn=KDE;
X-KDE-autostart-after=panel
EOF
cat > "$ROOT/usr/bin/aureon-install-if-requested" <<'EOF'
#!/bin/sh
# Only auto-launch the installer when the GRUB "Install" entry was chosen.
if grep -qw 'aureon.installer=1' /proc/cmdline; then
    exec /usr/bin/aureon-installer
fi
exit 0
EOF
chmod 755 "$ROOT/usr/bin/aureon-install-if-requested"

# ---- live session account (no password, NOPASSWD sudo, deleted on install) ----
for g in audio video plugdev netdev bluetooth cdrom dip scanner; do
    chroot "$ROOT" getent group "$g" >/dev/null || chroot "$ROOT" groupadd "$g"
done
chroot "$ROOT" useradd -m -u 999 -s /bin/bash -G sudo,audio,video,plugdev,netdev,bluetooth,cdrom,dip,scanner aureon
chroot "$ROOT" passwd -l aureon >/dev/null
cat > "$ROOT/etc/sudoers.d/99-aureon-live" <<'EOF'
# Live ISO only. Removed by Calamares during installation.
aureon ALL=(ALL) NOPASSWD: ALL
EOF
chmod 440 "$ROOT/etc/sudoers.d/99-aureon-live"
# Seed the live user's config from skel
cp -a "$ROOT/etc/skel/." "$ROOT/home/aureon/"
chown -R 999:999 "$ROOT/home/aureon"

# Live session tweaks: disable screen locking and DPMS timeout on the live medium.
cat > "$ROOT/home/aureon/.config/kscreenlockerrc" <<'EOF'
[Daemon]
Autolock=false
LockOnResume=false
EOF
chown 999:999 "$ROOT/home/aureon/.config/kscreenlockerrc"

# ---- Aureon archive keyring + sources (online repo, not contacted at build) ----
if [[ -f "$DEBS/aureon-archive-keyring.gpg" ]]; then
    install -Dm644 "$DEBS/aureon-archive-keyring.gpg" "$ROOT/usr/share/keyrings/aureon-archive-keyring.gpg"
fi

# ---- Custom repo packages already copied? install now ----
log "Installing Aureon packages into rootfs"
install -d "$ROOT/tmp/aureon-debs"
# Install the base/tools/desktop/gaming packages, but never the optional
# NVIDIA metapackage: proprietary drivers require explicit user consent.
for deb in "$DEBS"/*.deb; do
    case "$(basename "$deb")" in
        aureon-nvidia_*) continue ;;
    esac
    cp "$deb" "$ROOT/tmp/aureon-debs/"
done
if compgen -G "$ROOT/tmp/aureon-debs/*.deb" >/dev/null; then
    chroot "$ROOT" bash -c 'dpkg -i /tmp/aureon-debs/*.deb' || die "Aureon package installation failed"
    rm -rf "$ROOT/tmp/aureon-debs"
fi

# Gemini Lake SOF compatibility link. Debian ships community/sof-apl.ri and the
# GLK topologies but omits the upstream-compatible community/sof-glk.ri name.
SOF_COMMUNITY="$ROOT/usr/lib/firmware/intel/sof/community"
if [[ -f "$SOF_COMMUNITY/sof-apl.ri" ]]; then
    ln -sfn sof-apl.ri "$SOF_COMMUNITY/sof-glk.ri"
fi

# Online Aureon repository (signed). Added after all package operations.
cat > "$ROOT/etc/apt/sources.list.d/aureon.sources" <<EOF
Types: deb
URIs: $AUREON_REPO_URL $AUREON_REPO_CDN_URL $AUREON_REPO_MIRROR_URL
Suites: stable
Components: main
Architectures: amd64
Signed-By: /usr/share/keyrings/aureon-archive-keyring.gpg
Enabled: yes
EOF

# ---- APT defaults / preferences ----
cat > "$ROOT/etc/apt/apt.conf.d/51aureon" <<'EOF'
APT::Get::AutomaticRemove "true";
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
Acquire::Languages "none";
EOF

########################################################################
# 6. Final configuration
########################################################################
log "Finalising live system"

# Enable display manager, networking, audio, portals
chroot "$ROOT" systemctl enable sddm NetworkManager bluetooth pipewire wireplumber power-profiles-daemon zramswap earlyoom >/dev/null 2>&1 || true
# Lightweight boot: do not block on a network wait when NetworkManager is enough.
chroot "$ROOT" systemctl disable NetworkManager-wait-online.service >/dev/null 2>&1 || true
chroot "$ROOT" systemctl set-default graphical.target >/dev/null 2>&1 || true
chroot "$ROOT" systemctl enable systemd-timesyncd >/dev/null 2>&1 || true

# Branded issue for the live console
chroot "$ROOT" bash -c 'update-rc.d sddm defaults >/dev/null 2>&1 || true'

# Machine identity must be regenerated on first boot
rm -f "$ROOT/etc/machine-id" "$ROOT/var/lib/dbus/machine-id"
touch "$ROOT/etc/machine-id"
chmod 444 "$ROOT/etc/machine-id"

# Clean build leftovers
# Keep the package index so the Software Center and apt work on first boot
# without a network round-trip. It is refreshed by the daily update check.
rm -rf "$ROOT/tmp"/* "$ROOT/var/tmp"/*
: > "$ROOT/etc/resolv.conf"
rm -f "$ROOT/usr/sbin/policy-rc.d"
rm -rf "$ROOT/var/log/journal"/* "$ROOT/var/log"/*.log 2>/dev/null || true
find "$ROOT/var/log" -type f -delete 2>/dev/null || true

# Make sure no build-time apt proxy survives
rm -f "$ROOT/etc/apt/apt.conf.d/99aureon-build"

# Package inventory for the manifest
chroot "$ROOT" dpkg-query -W -f='${Package}\t${Version}\t${Architecture}\n' \
    > "$OUT/aureon-${AUREON_VERSION}-packages.txt" 2>/dev/null || true

# Rebuild initramfs after all overlays (Plymouth, live-boot, firmware)
log "Rebuilding initramfs"
chroot "$ROOT" update-initramfs -u -k all 2>&1 | tail -20

KERNEL=$(ls "$ROOT/boot"/vmlinuz-* 2>/dev/null | sort -V | tail -1)
INITRD=$(ls "$ROOT/boot"/initrd.img-* 2>/dev/null | sort -V | tail -1)
[[ -n "$KERNEL" && -n "$INITRD" ]] || die "kernel or initramfs not found in rootfs"
log "Kernel: $(basename "$KERNEL")"

cleanup_mounts

########################################################################
# 7. Squashfs + ISO
########################################################################
log "Creating squashfs"
mksquashfs "$ROOT" "$WORK/filesystem.squashfs" \
    -comp zstd -Xcompression-level 19 -b 1M -noappend -progress \
    -e proc/* -e sys/* -e dev/* -e run/* -e tmp/* \
    -e var/cache/apt/archives/* -e var/lib/apt/lists/* 2>&1 | tail -5

log "Assembling ISO tree"
mkdir -p "$ISOROOT/live" "$ISOROOT/boot/grub/themes/aureon" "$ISOROOT/.disk"
cp "$SRC/LICENSE" "$ISOROOT/LICENSE"
cp "$SRC/NOTICE.md" "$ISOROOT/NOTICE.md"
cp "$SRC/TRADEMARK.md" "$ISOROOT/TRADEMARK.md"
cp "$KERNEL" "$ISOROOT/live/vmlinuz"
cp "$INITRD" "$ISOROOT/live/initrd.img"
cp "$WORK/filesystem.squashfs" "$ISOROOT/live/filesystem.squashfs"
cp "$SRC/config/boot/grub/grub.cfg" "$ISOROOT/boot/grub/grub.cfg"
cp -a "$SRC/config/boot/grub/theme/." "$ISOROOT/boot/grub/themes/aureon/"
cp "$ASSETS/grub/background.png" "$ISOROOT/boot/grub/themes/aureon/background.png"
cp "$ROOT/boot/grub/themes/aureon/"*.pf2 "$ISOROOT/boot/grub/themes/aureon/"
printf 'Aureon Linux %s (%s) — %s\n' "$AUREON_VERSION" "$AUREON_CODENAME" "$(date -u +%Y-%m-%d)" > "$ISOROOT/.disk/info"
cat > "$ISOROOT/README.txt" <<EOF
Aureon Linux $AUREON_VERSION ($AUREON_CODENAME)
Published by Canyon Lake Labs — https://canyonlakelabs.com/aureon

Aureon Linux is an independent Debian-based distribution. It is not an
official Debian, KDE, Valve, Bazzite, or Nobara product.

Live session: boot the ISO. The live user has passwordless sudo for
installation only; no password is stored. Install with the desktop icon
or the "Install Aureon" boot entry.

Verify this image:
  sha256sum -c aureon-linux-${AUREON_VERSION_DISPLAY}-${AUREON_CODENAME_LOWER}-amd64.iso.sha256
EOF

log "Building hybrid BIOS/UEFI ISO"
grub-mkrescue -o "$OUT/$ISO_NAME" "$ISOROOT" \
    --modules="part_gpt part_msdos fat ext2 normal linux search search_label all_video gfxterm png" \
    -- -volid "AUREON_AURORA" 2>&1 | tail -20

cp -a "$REPO" "$OUT/repo"

cd "$OUT"
sha256sum "$ISO_NAME" > "$ISO_NAME.sha256"

cat > "$OUT/aureon-${AUREON_VERSION}-build-info.json" <<EOF
{
  "distribution": "$AUREON_NAME",
  "version": "$AUREON_VERSION",
  "codename": "$AUREON_CODENAME",
  "channel": "$AUREON_CHANNEL",
  "publisher": "$AUREON_PUBLISHER",
  "base": "Debian $AUREON_DEBIAN_VERSION ($AUREON_DEBIAN_SUITE)",
  "kernel": "$(basename "$KERNEL")",
  "desktop": "KDE Plasma 6 (Wayland default, X11 fallback)",
  "architecture": "$AUREON_ARCH",
  "iso": "$ISO_NAME",
  "built_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "builder": "$(uname -srm)",
  "packages": "$(wc -l < "$OUT/aureon-${AUREON_VERSION}-packages.txt")"
}
EOF

log "ISO summary"
ls -lh "$OUT/$ISO_NAME"
cat "$OUT/$ISO_NAME.sha256"
xorriso -indev "$OUT/$ISO_NAME" -pvd_info 2>/dev/null | grep -E 'Volume id|Volume size' || true

log "Build complete"
