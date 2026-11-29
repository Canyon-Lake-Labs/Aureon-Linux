# Aureon Linux 1.2 “Aurora” — release notes

Released 2026-11-28 by Canyon Lake Labs.

## 1.2.3 firmware and Driver Fetcher

- Setup ISO now carries the full common Wi-Fi and Ethernet firmware set:
  Intel, Realtek, Atheros, Broadcom, MediaTek, Broadcom Ethernet, NetXen,
  QLogic, Cavium, Netronome, Myricom, Libertas, ZD1211, IPW2x00, TI and
  b43/ath9k USB firmware, plus CPU microcode.
- New **Aureon Driver Fetcher**: inspects PCI/USB/network/rfkill/lsmod/dmesg,
  identifies firmware gaps, proposes a safe matched package plan with reasons,
  and installs only explicitly selected packages through `aureon-helper`.
- NVIDIA proprietary drivers remain an explicit opt-in; no automatic install.
- **Aureon Linux Server 1.2.3** is published on the `aureon-linux-server`
  branch: headless ISO, console installer with ext4/LUKS/separate-home layouts,
  Cockpit/SSH opt-in, full Wi-Fi/Ethernet firmware, signed updates and
  `aureon-server-update`. The server QEMU install completed through first boot
  and an update check verified all three signed sources.

## 1.2.2 visual identity and CDN update

- Simplified the master mark, wordmark, and all 14 app/system icons to a flat,
  two-colour geometric system.
- Rebuilt the five wallpapers (Aurora, Aurora Light, Nebula, Quantum, Minimal)
  as calmer, layered 4K scenes with a quiet left third for icons and panels.
- Added `https://aureon-cdn.canyonlakelabs.com` as a self-hosted signed APT/ISO
  mirror behind Cloudflare Tunnel, alongside GitHub Pages and jsDelivr.
- `aureon-repo` 1.2.4 carries all three update sources; the CDN supports
  resumable ISO range requests.

## 1.2.1 maintenance update

- Plain monochrome ASCII logo for Fastfetch, installed system-wide and in the
  new-user skeleton.
- Fastfetch system-information configuration (OS, kernel, desktop, WM, CPU, GPU,
  memory, disk, uptime, packages) with colors disabled.
- Two signed Aureon APT mirrors: GitHub Pages and a jsDelivr CDN fallback. APT
  tries both; metadata is signed by the same archive key.


Aureon 1.2 is the largest update since the first release: a new visual identity,
a lighter Plasma configuration, real laptop and hardware management, three
installation profiles, a revised installer, and nine new original applications.

## Highlights

- **Aurora visual identity** — new mark, boot art, wallpapers, icons, sounds,
  login/lock screen, and installer artwork. Dark and light themes share one
  cyan/violet/mint palette.
- **Minimal, Standard, and Gaming profiles** — selectable in the installer,
  changeable later from Control Center or `aureon profile`.
- **Laptop Manager** — battery health, brightness, keyboard backlight, radios,
  power profiles, thermal/fan readings, and diagnostics.
- **Hardware Center** — CPU/GPU/storage/memory inventory, SMART health, Vulkan
  and driver status.
- **Performance Tuner** — capability-gated CPU governor/EPP/power profiles,
  captured defaults, reset, and no boot-time tuning.
- **Control Center, Network Manager, Backup, Recovery, System Cleaner, Terminal**
  — all functional, using real system backends.
- **Update Center and Software Center** — clearer source labels and categories;
  Update Manager’s functionality is retained under the Update Center name.
- **Lightweight defaults** — faster animations, effects off by default, zram,
  earlyoom, a smaller journal, and no disabled security features.
- **Installer driver page** — NVIDIA proprietary is an explicit opt-in during
  installation; failure to download leaves nouveau in place.

## Applications

| Application | Package / command |
|---|---|
| Control Center | `aureon-control-center` |
| Laptop Manager | `aureon-laptop-manager` |
| Hardware Center | `aureon-hardware-center` |
| Performance Tuner | `aureon-performance-tuner` |
| Network Manager | `aureon-network-manager` |
| Backup | `aureon-backup` |
| Recovery | `aureon-recovery` |
| System Cleaner | `aureon-system-cleaner` |
| Terminal | `aureon-terminal` |
| Update Center | `aureon-updates` / `aureon-update-center` |
| Welcome, Software Center, System Manager, Gaming Center | retained |
| CLI | `aureon`, `aureon-benchmark` |

## Compatibility

- Base: Debian 13.8 “trixie”, amd64.
- Kernel: Debian `linux-image-amd64` 6.12.118.
- Desktop: KDE Plasma 6.3.6, Wayland default, X11 fallback.
- Installer: Calamares 3.3.14, hybrid BIOS/UEFI, ext4/Btrfs/XFS, LUKS2.
- Packages: APT/dpkg + optional Flatpak/Flathub.

## Known issues

- Physical NVIDIA/AMD/Intel GPUs, Wi-Fi, Bluetooth, Secure Boot, LUKS/Btrfs
  installs, suspend/resume, and keyboard backlights are **not tested by Canyon
  Lake Labs** in this release environment. QEMU results are not physical-hardware
  certification.
- Gamescope is not packaged in Debian 13; Gaming Center reports it as unavailable.
- Steam is not bundled and requires accepting Valve/NVIDIA terms and enabling
  i386 when installed from Gaming Center.
- The installer’s profile/driver steps depend on Calamares `packagechooser`
  behavior; see the test report for exactly what was exercised.
- Performance numbers in the test report are from QEMU/KVM, not a laptop.

## Upgrading

There is no in-place upgrade from 1.0 to 1.2 in this release. Back up user data
and perform a fresh installation. APT package upgrades within 1.2 are supported.

## Verification

Download the ISO and `.sha256`, verify the checksum, then boot the live medium.
The signed Aureon APT archive is published at
`https://canyon-lake-labs.github.io/software/`.

## License

Original Aureon work is source-available under the Canyon Lake Labs License 2.0
(`LicenseRef-CLL-2.0`). Debian, KDE, and third-party components retain their
upstream licenses. See `LICENSE`, `NOTICE.md`, and `TRADEMARK.md`.
