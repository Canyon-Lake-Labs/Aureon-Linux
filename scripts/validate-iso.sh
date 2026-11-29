#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Validate an Aureon ISO without booting it.
#   ./scripts/validate-iso.sh out/aureon-linux-1.3-delfino-amd64.iso
# Requires: xorriso, squashfs-tools, file, sha256sum. Run inside the build
# container if the host does not have them.
set -Eeuo pipefail

ISO="${1:?usage: validate-iso.sh ISO}"
[[ -f "$ISO" ]] || { echo "error: $ISO not found" >&2; exit 2; }

fail=0
ok()   { printf '  \033[1;32mPASS\033[0m  %s\n' "$*"; }
bad()  { printf '  \033[1;31mFAIL\033[0m  %s\n' "$*"; fail=$((fail+1)); }
note() { printf '  \033[1;36mINFO\033[0m  %s\n' "$*"; }

echo "==> Validating $ISO"

SIZE=$(stat -c%s "$ISO")
note "size: $SIZE bytes ($(numfmt --to=iec "$SIZE" 2>/dev/null || echo "$SIZE"))"
if (( SIZE > 800*1024*1024 )); then ok "ISO is larger than 800 MiB"; else bad "ISO is unexpectedly small"; fi

if [[ -f "$ISO.sha256" ]]; then
    if (cd "$(dirname "$ISO")" && sha256sum -c "$(basename "$ISO").sha256" >/dev/null 2>&1); then
        ok "SHA-256 checksum matches"
    else
        bad "SHA-256 checksum does not match"
    fi
else
    note "no .sha256 file next to the ISO"
fi

if xorriso -indev "$ISO" -pvd_info >/tmp/aureon-pvd.txt 2>/dev/null; then
    ok "ISO 9660 volume is readable"
    grep -E "Volume id|Volume size" /tmp/aureon-pvd.txt | sed 's/^/        /' || true
else
    bad "xorriso cannot read the ISO"
fi

if xorriso -indev "$ISO" -report_el_torito plain 2>/dev/null | grep -qi "El Torito"; then
    ok "El Torito boot record present (hybrid BIOS/UEFI)"
else
    bad "no El Torito boot record"
fi

LIST=$(xorriso -indev "$ISO" -find / -type f -exec lsdl 2>/dev/null || true)
for required in \
    /live/vmlinuz \
    /live/initrd.img \
    /live/filesystem.squashfs \
    /boot/grub/grub.cfg \
    /boot/grub/themes/aureon/theme.txt \
    /boot/grub/themes/aureon/background.png; do
    if grep -q "$required" <<<"$LIST"; then
        ok "present: $required"
    else
        bad "missing: $required"
    fi
done

if grep -qiE 'EFI/BOOT/BOOTX64\.EFI|System/Library/CoreServices/boot\.efi' <<<"$LIST"; then
    ok "UEFI fallback boot image present"
else
    bad "missing UEFI boot image"
fi

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

if xorriso -osirrox on -indev "$ISO" -extract /live/filesystem.squashfs "$WORK/fs.squashfs" >/dev/null 2>&1; then
    ok "filesystem.squashfs extracted"
    if unsquashfs -s "$WORK/fs.squashfs" >/dev/null 2>&1; then
        ok "squashfs superblock is valid"
    else
        bad "squashfs is corrupt"
    fi
    SQUASH_LIST=$(unsquashfs -ll "$WORK/fs.squashfs" 2>/dev/null || true)
    if unsquashfs -cat "$WORK/fs.squashfs" etc/os-release 2>/dev/null | grep -q '^ID=aureon'; then
        ok "os-release identifies Aureon"
    else
        bad "os-release is missing or not Aureon"
    fi
    if unsquashfs -cat "$WORK/fs.squashfs" etc/os-release 2>/dev/null | grep -q 'VERSION_ID="1.3'; then
        ok "os-release is version 1.3"
    else
        bad "os-release does not identify version 1.3"
    fi
    for f in \
        usr/bin/aureon \
        usr/bin/aureon-welcome \
        usr/bin/aureon-software \
        usr/bin/aureon-system \
        usr/bin/aureon-updates \
        usr/bin/aureon-gaming \
        usr/bin/aureon-control-center \
        usr/bin/aureon-theme-manager \
        usr/bin/aureon-accounts \
        usr/bin/aureon-laptop-manager \
        usr/bin/aureon-hardware-center \
        usr/bin/aureon-performance-tuner \
        usr/bin/aureon-network-manager \
        usr/bin/aureon-backup \
        usr/bin/aureon-recovery \
        usr/bin/aureon-system-cleaner \
        usr/bin/aureon-terminal \
        usr/bin/aureon-benchmark \
        usr/libexec/aureon-helper \
        etc/calamares/settings.conf \
        etc/calamares/modules/packagechooser-profile.conf \
        etc/calamares/modules/packagechooser-drivers.conf \
        etc/calamares/modules/contextualprocess.conf \
        etc/calamares/modules/removeuser.conf \
        etc/calamares/branding/aureon/branding.desc \
        etc/aureon/profile \
        etc/systemd/system/aureon-benchmark.service \
        etc/systemd/system/aureon-benchmark.timer \
        usr/share/sddm/themes/aureon/Main.qml \
        usr/share/plasma/look-and-feel/com.canyonlakelabs.aureon/contents/defaults \
        usr/share/color-schemes/AureonDark.colors \
        usr/share/wallpapers/aureon-delfino/contents/images/3840x2160.png \
        usr/share/aureon/themes/7/theme.json \
        usr/share/aureon/themes/xp/previews/blue.png \
        usr/share/plymouth/themes/aureon/aureon.script \
        usr/share/applications/aureon-welcome.desktop \
        usr/share/applications/aureon-gaming.desktop \
        usr/share/applications/aureon-control-center.desktop \
        usr/share/applications/aureon-laptop-manager.desktop \
        usr/share/applications/aureon-hardware-center.desktop \
        usr/share/applications/aureon-performance-tuner.desktop \
        usr/share/applications/aureon-theme-manager.desktop \
        usr/share/applications/aureon-accounts.desktop; do
        if grep -q "squashfs-root/$f$" <<<"$SQUASH_LIST"; then
            ok "rootfs: $f"
        else
            bad "rootfs missing: $f"
        fi
    done
    for fw in         usr/lib/firmware/iwlwifi-9000-pu-b0-jf-b0-46.ucode         usr/lib/firmware/ath10k         usr/lib/firmware/rtl_nic         usr/lib/firmware/brcm         usr/sbin/wpa_supplicant         etc/NetworkManager/conf.d/10-aureon-wifi.conf; do
        if grep -q "squashfs-root/$fw" <<<"$SQUASH_LIST"; then
            ok "Wi-Fi payload: $fw"
        else
            bad "Wi-Fi payload missing: $fw"
        fi
    done
    if grep -q 'usr/lib/firmware/intel/sof/community/sof-glk.ri ->' <<<"$SQUASH_LIST"; then
        ok "Gemini Lake SOF compatibility link present"
    else
        bad "Gemini Lake SOF compatibility link missing"
    fi
    if grep -q 'usr/share/aureon/themes/ubuntu-unity/theme.json' <<<"$SQUASH_LIST"; then
        ok "Delfino theme catalog present"
    else
        bad "Delfino theme catalog missing"
    fi
    if grep -q 'usr/share/sounds/Aureon/stereo/' <<<"$SQUASH_LIST"; then
        ok "Aureon sound theme present"
    else
        bad "Aureon sound theme missing"
    fi
    if unsquashfs -cat "$WORK/fs.squashfs" etc/sudoers.d/99-aureon-live 2>/dev/null | grep -q 'NOPASSWD'; then
        note "live sudo rule present (installer removes it from the target)"
    fi
    if unsquashfs -cat "$WORK/fs.squashfs" etc/sddm.conf.d/20-aureon-live.conf 2>/dev/null | grep -q 'User=aureon'; then
        note "live autologin configured (installer removes it from the target)"
    fi
else
    bad "could not extract filesystem.squashfs"
fi

if xorriso -osirrox on -indev "$ISO" -extract /boot/grub/grub.cfg "$WORK/grub.cfg" >/dev/null 2>&1; then
    if grep -q "Live Desktop" "$WORK/grub.cfg" && grep -q "boot=live" "$WORK/grub.cfg"; then
        ok "Aureon live boot entries present"
    else
        bad "GRUB menu entries look wrong"
    fi
    if grep -q "Recovery Console" "$WORK/grub.cfg" && grep -q "Safe Graphics" "$WORK/grub.cfg"; then
        ok "recovery and safe-graphics boot entries present"
    else
        bad "recovery/safe-graphics boot entries missing"
    fi
fi

echo
if (( fail == 0 )); then
    echo -e "\033[1;32mISO validation PASSED\033[0m"
    exit 0
fi
echo -e "\033[1;31mISO validation FAILED ($fail check(s))\033[0m"
exit 1
