# Aureon Linux 1.3.1-beta3 “Delfino” — release notes

Released 2026-11-29 by Canyon Lake Labs.

## 1.3.1-beta3 — KDE-first desktop, sessions and Gaming Hub

- **Aureon KDE is now the default and flagship Plasma experience.** It uses a
  deep navy/teal palette, cyan accent, floating rounded bottom panel and
  refreshed original wallpaper. The other seven Plasma experiences remain
  selectable.
- Theme artwork and previews were regenerated with Claude from observed
  Windows 7/10/11, Ubuntu 24.04, Xfce 4.18 and Bazzite references. No upstream
  artwork or code was copied. Because the old `live-*.png` captures predate the
  refresh, every theme is honestly recorded as **partially tested** until new
  QEMU captures are made.
- **Xfce 4** and an **Ubuntu-style GNOME** session can be installed on demand
  from Theme Manager → Desktop sessions. They are real Debian sessions
  selected at SDDM, not Plasma skins. KDE remains installed and selected by
  default. The Ubuntu option uses GNOME Shell plus Yaru and Debian Dash to Dock; it is
  not Canonical Ubuntu and is not endorsed by Canonical.
- **Gaming Hub** now has an honest Steam/Proton/overlay/GPU status hero and a
  clear Install Steam / Launch Gaming Mode action. Steam install uses the
  dedicated helper path that enables i386, refreshes APT, and installs
  `steam-installer`; the generic APT path previously bypassed those steps.
- Fixed APT candidate detection: `Installed: (none)` no longer makes
  uninstalled Steam, Lutris, Wine and other components look unavailable.
- Wi-Fi scan fallback: if NetworkManager throttles an immediate rescan, the
  Network Manager shows the cached scan instead of falsely reporting no
  networks. The UI now distinguishes Wi-Fi off, no adapter/no results, and a
  real list.
- Added the mainstream-distribution license audit and clean-room functional
  specifications under `docs/`. No GPL/AGPL/CC-BY-SA implementation was copied.
- Verified in QEMU: virtual `mac80211_hwsim` Wi-Fi with a hostapd AP and a
  real `nmcli`/Network Manager scan result; Xfce 4 login; GNOME + Yaru +
  Dash to Dock login. Physical Chromebook Wi-Fi/Bluetooth/audio, fresh theme
  screenshots, Secure Boot, LUKS and PolicyKit account mutation remain
  unverified.

## 1.3.1-beta2 — Wi-Fi, firmware and repair

- Expanded Debian 13 firmware manifest: Marvell Prestera,
  older Broadcom bnx2, Intel misc, Intel graphics, AST/Cirrus/Samsung/Siano
  in addition to the existing Intel, Realtek, Atheros,
  Broadcom, MediaTek, Ethernet, Bluetooth and SOF packages.
- `NetworkManager`, `wpa_supplicant`, `iw`, `wireless-regdb`, `rfkill`,
  `ethtool`, VPN plugins and connection editor are installed from the setup
  image.
- New `aureon network repair` and Network Manager **Repair Wi-Fi** action:
  clears a soft rfkill block and asks NetworkManager to enable Wi-Fi through
  the fixed Aureon helper. It does not alter credentials or security settings.
- `aureon network diagnose` now reports real `iw` inventory and kernel
  firmware errors, and explicitly calls out missing `wpa_supplicant`, rfkill
  blocks and unavailable Wi-Fi devices.
- `NetworkManager` gets conservative Wi-Fi defaults: no random scan MAC and
  powersave enabled. Diagnostics remain the source of truth; no physical
  Chromebook is claimed fixed.
- Beta2 keeps the real theme screenshots and live-test verification records.
- Still unverified: physical iwlwifi Wi-Fi, Bluetooth, Chromebook SOF audio,
  suspend/resume, Secure Boot, LUKS, account mutation through PolicyKit.

## 1.3.1-beta1 — real previews and verification

- All 13 theme variants now show actual 1280x800 QEMU desktop screenshots in
  the Theme Manager. The generated illustrations remain available as fallback
  art.
- The theme catalog records what was live-tested: date, QEMU environment,
  tested variants and limits. Theme Manager shows LIVE-TESTED, PARTIALLY
  TESTED or NOT LIVE-TESTED clearly.
- `aureon-theme-manager --list --json` includes the verification summary.
- Beta build and channel metadata: `1.3.1-beta1`, codename Delfino.
- Network diagnostics fixed for single-field `nmcli` output; `iproute2` added.
- Physical Chromebook Wi-Fi/audio, account mutation through PolicyKit and
  Secure Boot/LUKS remain unverified.

## 1.3 Delfino — desktop experiences and account login

- Eight selectable Plasma 6 desktop experiences, all using original Aureon
  artwork: Aureon Luna (XP-inspired, blue/silver/olive), Aureon Aero (the
  default Windows 7-inspired experience), Aureon Metro (Windows 10-inspired),
  Aureon Fluent (Windows 11-inspired, centred or left), Aureon Ubuntu, Aureon
  Unity, Aureon Classic and native Aureon KDE.
- New **Aureon Theme Manager** with previews, dependency checks, asynchronous
  apply with real command output, rollback/restore, reset, and safe
  import/export of user themes. Per-user selection survives reboot.
- Aureon Aero is applied by first-login; the native Aureon KDE experience is
  the fallback if a custom layout cannot load.
- Delfino GRUB theme, countdown, compatibility/recovery/firmware entries and a
  new Plymouth animation and status display.
- SDDM lists local accounts for selection, with an explicit **Other user**
  manual-username mode, password visibility toggle, session selection and
  power controls. Automatic login remains opt-in and off by default.
- **Aureon Accounts** manages local users through AccountsService and
  PolicyKit: create, remove, display name, password, administrator role and
  opt-in automatic login. The home directory is retained on deletion.
- Wi-Fi/audio packaging corrections: `wpasupplicant`, `iw`, `wireless-regdb`,
  `firmware-sof-signed`, `pipewire-audio`, Bluetooth SPA and `bluez-firmware`.
  The build creates the upstream-compatible Gemini Lake `community/sof-glk.ri`
  link to Debian's `sof-apl.ri`; this is a packaging fix, not a claim that
  every Chromebook codec works.
- New real diagnostics: `aureon audio status|diagnose` and
  `aureon network status|diagnose`.
- Physical Chromebook Wi-Fi/audio, UEFI Secure Boot, LUKS installs and other
  hardware paths remain release blockers until tested on real hardware.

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
