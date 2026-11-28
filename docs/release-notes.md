# Aureon Linux 1.0 “Cascade” — release notes

Released 2026-11-28 · Debian 13 (trixie) base · amd64

## Highlights

- First public release of Aureon Linux, published by Canyon Lake Labs.
- KDE Plasma 6.3 on Wayland by default, X11 session available.
- Linux 6.12 LTS kernel with firmware, Intel/AMD microcode, DKMS, and headers.
- Calamares 3.3 installer with Aureon branding, ext4/Btrfs, LUKS2,
  UEFI and BIOS.
- Signed Aureon APT archive and six original applications.
- Gaming stack: MangoHud, GameMode, GOverlay, Vulkan tools, DXVK, vkBasalt,
  Wine, Lutris, OBS Studio; Steam and Flathub apps are opt-in.
- Complete visual identity: logo, five wallpapers, GRUB, Plymouth, SDDM,
  Plasma splash, color schemes, icons, cursors, sounds, installer art.
- Security defaults: AppArmor, UFW, automatic security updates, signed metadata,
  optional disk encryption, Flatpak sandboxing, no telemetry.

## Components

| | |
|---|---|
| Kernel | Debian `linux-image-amd64` 6.12 |
| Desktop | KDE Plasma 6.3.6, KDE Frameworks 6, KDE Gear 25.04 |
| Display server | Wayland (KWin), X11 fallback |
| Audio | PipeWire 1.4 + WirePlumber 0.5 |
| Network | NetworkManager 1.52 |
| Installer | Calamares 3.3.14 |
| Bootloader | GRUB 2.12 (BIOS + UEFI) |
| Package manager | APT/dpkg 3.x, Flatpak 1.16 (Flathub opt-in) |
| Applications | `aureon` 1.0.0 suite |

## Known issues

- **Secure Boot:** the ISO is not signed by Canyon Lake Labs. Disable Secure
  Boot to boot the live media, or enroll the installed system's shim/MOK. The
  NVIDIA proprietary module also requires MOK enrollment or Secure Boot off.
- **Gamescope:** not packaged in Debian 13. Gaming Mode uses Steam Big Picture
  and automatically uses `gamescope` if the user installs a compatible build.
- **Hardware validation:** the release was validated in QEMU/KVM, not on
  physical NVIDIA/AMD/Intel GPUs, Wi-Fi, Bluetooth, printers, or Secure Boot
  hardware. See [hardware.md](hardware.md).
- **Installer automation:** the installer was launched and its configuration
  validated, but a fully unattended end-to-end installation is not part of the
  automated test suite.
- **Discord, Heroic, Bottles:** not in Debian; install from Flathub after
  enabling it.
- **Hibernation:** not configured with encrypted swap.
- **ARM64:** not supported.
- **SDDM/GRUB on installed systems:** the published 1.0.0 image may show the
  stock SDDM greeter and GRUB menu after installation; the live session and
  autologin are unaffected. A post-install restore is present in the source
  tree and will be included in the next image refresh.
- **Installer password check:** `cracklib-runtime` is included in the updated
  source manifest; the published image may need it installed in the live
  session before setting a password.

## Upgrade and installation

Fresh installation is recommended for 1.0. There is no earlier release to
upgrade from. Future minor releases will document in-place upgrade steps and
will not move the Debian base automatically.

## Verification

Every release publishes a SHA-256 checksum. The APT archive is signed; verify the
key fingerprint against the release announcement. Development and release-
candidate artifacts are labelled and must not be used as Stable.

## Credits

Canyon Lake Labs wrote the Aureon applications, build system, branding, and
configuration. Aureon stands on Debian, KDE, Mesa, PipeWire, NetworkManager,
Calamares, Flatpak, and many other open-source projects. Thank you to their
maintainers.

Aureon is an independent distribution and is not affiliated with or endorsed by
Debian, KDE, Valve, Bazzite, or Nobara.
