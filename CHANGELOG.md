## 1.3.1-beta2 — Wi-Fi repair and complete firmware

- Added missing Debian 13 firmware packages for Marvell, Intel,
  Broadcom bnx2, AST/Cirrus/Samsung/Siano.
- Added NetworkManager Wi-Fi defaults, VPN plugins and connection editor.
- Added fixed-helper `wifi-repair` action and Network Manager/CLI repair.
- Expanded Wi-Fi diagnostics with `iw`, rfkill, wpa_supplicant and kernel
  firmware errors.
- Version updated to 1.3.1-beta2; beta1 evidence and release preserved.

## 1.3.1-beta1 — real beta evidence

- Theme previews replaced with actual 1280x800 QEMU screenshots for all 13
  variants; the original illustrations are retained under `preview_svg`.
- Theme catalog carries a live-test verification record: date, QEMU
  environment, tested variants and notes.
- Theme Manager displays LIVE-TESTED / PARTIALLY TESTED / NOT LIVE-TESTED
  status and exposes the verification summary in JSON.
- Beta version and channel metadata updated to 1.3.1-beta1.
- NetworkManager single-field terse-output parser fixed; `iproute2` added.
- Accounts package and timeout handling retained; physical/account mutation
  validation remains documented as unverified.

## 1.3 Delfino — development

- Added eight-theme Delfino catalog, Theme Manager, package split, tests and
  original theme assets.
- Added Delfino GRUB/Plymouth branding and SDDM account selection.
- Added network/audio packages, Gemini Lake SOF link and diagnostics CLI.
- Updated version metadata and build integration.

# Changelog

All notable changes to Aureon Linux. The application suite has its own
changelog in the `software` repository; this file covers the distribution.

## 1.2.1 — “Aurora” maintenance (2026-11-28)

### Added

- Plain monochrome Fastfetch ASCII mark, system-wide Fastfetch config, and
  new-user skeleton config.
- Secondary signed APT mirror (`cdn.jsdelivr.net` GitHub mirror) alongside the
  GitHub Pages archive.
- `aureon-repo` package version 1.2.1 carrying both repository URIs.

## 1.2.0 — “Aurora” (2026-11-28)

### Visual identity

- New Aurora mark, wordmark, boot logo, GRUB theme, Plymouth splash, SDDM
  greeter, Plasma splash, installer art, welcome art, software-center branding,
  application icons, system icons, sounds, and five-wallpaper family.
- New palette: obsidian, ion cyan (`#38E1FF`), plasma violet (`#8B5CF6`),
  aurora mint (`#5EEAD4`), starlight, and canyon gold (`#F0C674`).
- Dark and light KDE color schemes, lock-screen wallpaper, and a redesigned
  Calamares stylesheet.

### Performance and lightweight defaults

- KDE animation duration reduced to 0.6; blur and contrast compositor effects
  disabled by default while scale/slide/fade remain.
- zram swap at 25% of RAM (zstd), earlyoom, and a 200 MiB / 7-day journal cap.
- `NetworkManager-wait-online.service` disabled to shorten boot.
- No security service is disabled for performance. AppArmor, UFW, signed APT
  updates, and optional LUKS2 remain.
- `aureon-benchmark` collects real idle CPU/RAM, service count, boot time, disk
  use, package count, and CLI startup from a running system.

### Installation profiles

- Minimal, Standard, and Gaming profiles in the installer, represented by
  package selections and `/etc/aureon/profile`.
- `aureon-profile-minimal`, `aureon-profile-standard`, and
  `aureon-profile-gaming` metapackages.
- Profile switching from Control Center, `aureon profile --set`, and the
  validated helper action.
- The installer removes optional gaming packages for Minimal and Standard.

### Laptop and hardware

- Aureon Laptop Manager: battery health, charging, time estimate, brightness,
  keyboard backlight, power profiles, Wi-Fi/Bluetooth, rfkill, thermals, fans,
  and diagnostics.
- Aureon Hardware Center: CPU, GPU, storage, SMART, memory, thermal, fan, and
  driver inventory.
- Aureon Performance Tuner: capability-gated CPU governor, EPP, and power
  profile selection; captures defaults and supports reset. No voltage, fan
  curve, or GPU clock writes; no boot-time tuning.
- Single-owner power policy with conflict detection for TLP, tuned, thermald,
  auto-cpufreq, and power-profiles-daemon.

### Applications

- New Control Center, Laptop Manager, Hardware Center, Performance Tuner,
  Network Manager, Backup, Recovery, System Cleaner, and Terminal.
- Update Manager is presented as **Update Center**.
- Software Center now labels Aureon official, Debian, proprietary/non-free, and
  third-party packages and can filter by source.
- Gaming Center retains Gaming Mode and per-launcher MangoHud/GameMode profiles.

### Installer and boot

- Profile and graphics-driver pages; the driver page makes NVIDIA proprietary
  an explicit opt-in and leaves nouveau in place if the network install fails.
- Stock Calamares contextualprocess job writes the profile/driver markers and applies
  the optional package changes.
- Recovery console and safe-graphics entries in the live GRUB menu.
- Post-install cleanup restores the Aureon GRUB theme and SDDM configuration,
  removes the live account and its sudo rule, and enables the default services.

### Security

- AppArmor, UFW, signed APT metadata, automatic security updates, and optional
  LUKS2 remain enabled by default.
- Privileged helper gains validated backlight/LED, CPU governor/EPP, power
  profile, SMART, journal vacuum, APT clean, GRUB refresh, initramfs rebuild,
  Bluetooth power, and profile actions. No arbitrary shell action was added.

### Documentation

- Added `docs/performance.md`, `docs/laptop.md`, and `docs/installer.md`.
- Added shared agent instructions under `instructions/`.
- Updated the website, README, architecture, hardware, and update guides.

## 1.0.0 — “Cascade”

- First public ISO: Debian 13, KDE Plasma 6, Calamares, branded GRUB/Plymouth/
  SDDM, five original applications, signed APT repository, and gaming stack.
