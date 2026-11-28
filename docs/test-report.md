# Aureon Linux 1.0 “Cascade” — test report

Tested 2026-11-28 by Canyon Lake Labs in QEMU/KVM. This is not a claim of
physical-hardware validation.

## Artifact

| | |
|---|---|
| ISO | `aureon-linux-1.0-cascade-amd64.iso` |
| Size | 1,891,203,072 bytes (1.76 GiB) |
| SHA-256 | `1a628866a2ea0c5d7cac85bc4dbe919c14ffce245f2421550b2b54e481f1b4c3` |
| Base | Debian 13.8 (trixie) |
| Kernel | 6.12.118+deb13-amd64 |
| Desktop | KDE Plasma 6.3.6, Wayland session |

## Passed

- Docker-based ISO build and repeatable package/asset stages.
- `validate-iso.sh`: ISO 9660, El Torito, UEFI fallback image, GRUB config,
  kernel/initramfs/squashfs presence, squashfs integrity, `ID=aureon`,
  all six Aureon executables, Calamares config, SDDM theme, look-and-feel,
  color schemes, wallpapers, Plymouth, desktop entries, sound theme.
- QEMU/KVM UEFI boot at 1280×800 with standard VGA; SDDM autologin.
- KDE Plasma desktop, Aurora/Cascade wallpaper, panel, system tray, clock.
- Welcome Center (all pages), Software Center (APT index, package details,
  licenses/sources), System Manager, Update Manager (3 Debian updates shown),
  Gaming Center (Steam available; Lutris, Wine, MangoHud, GameMode, GOverlay,
  Vulkan, DXVK, vkBasalt, OBS installed).
- `aureon system`, `aureon doctor` (no failures in the final configuration;
  root-free-space and pending-update warnings expected on a live medium).
- Konsole with the Aureon dark color scheme and profile.
- Calamares launch, branded dark UI, language/keyboard, GPT partitioning on a
  24 GiB virtio disk, ext4 + swap, user creation, installation to completion.
- First boot of the installed system and Plasma desktop after login.

## Known issues in the published 1.0.0 image

- **SDDM greeter fallback:** the live session autologins correctly, but the
  installed system’s greeter has been observed falling back to SDDM’s embedded
  theme in QEMU. The custom theme loads in `sddm-greeter-qt6 --test-mode`.
  Under investigation; not security-impacting.
- **Installed GRUB theme:** Calamares rewrites `/etc/default/grub`; the
  published image may show the stock GRUB menu after installation. The source
  tree now restores `/usr/share/aureon/grub-defaults` in a post-install
  `shellprocess` step (not present in the already-published ISO).
- **Live account cleanup:** the published image’s installer may leave
  `/home/aureon` behind. The passwordless sudo rule is removed. Source now
  uses a single post-install shell script with forced removal.
- **Installer password check:** the published image lacks `cracklib-runtime`,
  so libpwquality can reject passwords with a dictionary-loading error.
  Workaround: install `cracklib-runtime` in the live session before installing,
  or use the updated source build. The source package list now includes it.
- Installed Plasma took ~30 seconds to paint after login under software
  rendering (bochs VGA). The live session paints normally.
- QEMU’s 1600×900 custom VGA mode produced a black X/Wayland screen; standard
  VGA at 1280×800 works. This is a QEMU display limitation, not a hardware
  claim.

## Not tested

- Physical NVIDIA, AMD, or Intel GPUs; PRIME/Optimus; CUDA.
- Wi-Fi, Bluetooth, printers, suspend/resume, fingerprint readers.
- Secure Boot booting of the ISO (the ISO is unsigned; MOK/shim procedures are
  documented but not hardware-validated).
- Installation alongside Windows, LUKS installation, Btrfs installation,
  low-resource profile, and ARM64 (unsupported).
- Full unattended installation automation (the GUI install was driven manually
  through VNC).

## VNC demonstration

The live ISO was booted under QEMU/KVM and exposed through a named Cloudflare
Tunnel with noVNC at:

`https://aureon-vnc.canyonlakelabs.com/vnc.html?autoconnect=true&resize=scale`

VNC password: `Aur3on8!` (change/close the tunnel after testing).

This is a demonstration of the unmodified ISO, not a hosted production service.
