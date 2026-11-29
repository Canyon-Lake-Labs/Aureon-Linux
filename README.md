# Aureon Linux

<p align="center">
  <img src="config/branding/logo/aureon-mark.svg" width="128" alt="Aureon Linux">
</p>

<p align="center"><strong>Clarity. Performance. Freedom.</strong><br>
A Debian-based desktop operating system by <a href="https://canyonlakelabs.com">Canyon Lake Labs</a>.</p>

---

**Aureon Linux 1.3.1-beta3 “Delfino”** is an independently maintained Linux distribution built on
Debian 13 (trixie). It pairs Debian's stable package base and security process with a
carefully configured KDE Plasma 6 desktop, first-class gaming tooling, optional proprietary
driver support, and the Aureon application suite maintained in the companion
[`software`](https://github.com/Canyon-Lake-Labs/software) repository.

Aureon is **not** an official Debian, KDE, Valve, Bazzite, or Nobara product. It is not
affiliated with or endorsed by those projects. See [TRADEMARK.md](TRADEMARK.md) and
[docs/licensing.md](docs/licensing.md).

## Release identity

| Field | Value |
|---|---|
| Distribution | Aureon Linux |
| Publisher | Canyon Lake Labs |
| Version | 1.3.1-beta3 |
| Codename | Delfino |
| Base | Debian 13 “trixie” |
| Desktop | KDE Plasma 6.3 (Wayland default, X11 available) |
| Kernel | Debian linux-image-amd64 6.12 LTS |
| Init | systemd |
| Package manager | APT (dpkg), Flatpak optional |
| Architectures | amd64 |
| Support window | 24 months from release (security updates via Debian) |

Versioning is `MAJOR.MINOR.PATCH`. Major releases may change the Debian base; minor
releases add features without a base transition; patch releases are image refreshes and
security rollups. Every release carries a lake-inspired codename — Delfino is the third; Aurora and Cascade remain in the project history.

## What makes Aureon different

- **A coherent identity** — one palette, one logo system, GRUB, Plymouth, SDDM, Plasma,
  wallpapers, sounds, cursors, icons, installer, and documentation designed together.
- **Delfino experiences** — eight selectable Plasma 6 experiences, with
  **Aureon KDE as the default and flagship**: Aureon XP, Aureon 7, Aureon 10,
  Aureon 11, three Ubuntu-inspired layouts, and Aureon KDE. Each changes panels,
  launcher, window decoration, colours, icons, cursors, sounds, wallpaper and
  effects.
- **Optional real sessions** — Xfce 4 and an Ubuntu-style GNOME session can be
  installed from Theme Manager. They are separate Debian sessions selected at
  SDDM, not fake Plasma layouts, and KDE remains the default.
- **A real desktop** — Plasma 6 on Wayland with PipeWire, WirePlumber, NetworkManager,
  portal integration, and an X11 fallback session.
- **Gaming without compromise** — MangoHud, GameMode, GOverlay, Vulkan tools, DXVK,
  Wine, Lutris, OBS Studio preinstalled; Steam, Heroic, Bottles, and Discord are
  one-click installs with clear licensing.
- **Honest proprietary support** — non-free firmware and drivers are opt-in, explained,
  and installed from vendor/Debian repositories. Nothing restricted is silently bundled.
- **Canyon Lake Labs utilities** — Control Center, Laptop Manager, Hardware Center,
  Performance Tuner, Network Manager, Theme Manager, Accounts, Backup, Recovery,
  System Cleaner, Terminal, Welcome, Software Center, Update Center, Gaming Center,
  Driver Fetcher, and the `aureon` CLI.
- **Three real profiles** — Minimal, Standard, and Gaming package selections in the
  installer, with a supported profile change from Control Center or `aureon profile`.
- **Laptop-first tuning** — battery health, brightness, keyboard backlight, radios,
  power-profiles-daemon, thermal/fan sensors, and capability-gated CPU tuning.
- **Lightweight defaults** — faster KDE animations, blur/contrast effects off by default,
  zram (25% of RAM), earlyoom, a 200 MiB journal cap, and no security service disabled.
- **Installer you can use** — Calamares with Aureon branding, ext4/Btrfs, optional LUKS,
  UEFI and BIOS support, automatic or manual partitioning.
- **Reproducible, automated builds** — a documented Docker-based ISO pipeline and GitHub
  Actions workflows with validation gates.
- **Source-available licensing** — the original Aureon work is licensed under the
  Canyon Lake Labs License 2.0; Debian and KDE components keep their own licenses.

## Repository layout

```
Aureon-Linux/
├── build/            Docker builder image and host-side entry point
├── config/           apt, boot, kde, branding, systemd, security, installer
├── packages/         Aureon metapackages and keyring packaging
├── kernel/           gaming kernel config fragments and build recipe
├── iso/              package manifest and live ISO definitions
├── scripts/          rootfs, squashfs, ISO, validation, repository tooling
├── repository/       APT repository metadata generator
├── docs/             installation, gaming, driver, security, and release docs
└── .github/          CI, release workflows, issue templates
```

## Building the ISO

Requirements: Linux x86-64, Docker (or Podman with Docker compatibility), ~25 GB free
disk, and network access to a Debian mirror.

```bash
git clone https://github.com/Canyon-Lake-Labs/Aureon-Linux.git
cd Aureon-Linux
./build/build-iso.sh
```

The ISO is written to `out/aureon-linux-1.3.1-beta3-delfino-amd64.iso` with a SHA-256 checksum
and build manifest beside it. Builds run inside a disposable Debian container; the host
does not need root and is not modified. See [docs/building.md](docs/building.md).

To validate an ISO:

```bash
./scripts/validate-iso.sh out/aureon-linux-1.3.1-beta3-delfino-amd64.iso
./scripts/qemu-smoke-test.sh out/aureon-linux-1.3.1-beta3-delfino-amd64.iso
```

## Documentation

| Guide | Link |
|---|---|
| Installation | [docs/installation.md](docs/installation.md) |
| Getting started | [docs/getting-started.md](docs/getting-started.md) |
| Delfino themes | [docs/delfino.md](docs/delfino.md) |
| Desktop sessions | [docs/sessions.md](docs/sessions.md) |
| Gaming | [docs/gaming.md](docs/gaming.md) |
| NVIDIA | [docs/nvidia.md](docs/nvidia.md) |
| AMD | [docs/amd.md](docs/amd.md) |
| Intel | [docs/intel.md](docs/intel.md) |
| Updates & releases | [docs/updates.md](docs/updates.md) |
| Repositories | [docs/repositories.md](docs/repositories.md) |
| Security | [docs/security.md](docs/security.md) |
| Troubleshooting | [docs/troubleshooting.md](docs/troubleshooting.md) |
| Licensing | [docs/licensing.md](docs/licensing.md) |
| FAQ | [docs/faq.md](docs/faq.md) |

## Reporting and contributing

Bug reports, hardware reports, and security reports are welcome. Read
[CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) first.
Code contributions are not accepted under section 11 of the license; do not send
patches or pull requests. Security issues must be reported privately as described in
[SECURITY.md](SECURITY.md).

## License

Aureon Linux is source-available under **The Canyon Lake Labs License, Version 2.0**
(`LicenseRef-CLL-2.0`). It is **not** an open-source license. Commercial use, AI/ML
use, public forks, and distribution of modified versions are prohibited. Unmodified
redistribution is allowed only under the conditions in section 3, including keeping
the Complete Source and attribution. Read [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

Debian, KDE, and other third-party components retain their own licenses and are not
covered by the CLL License. The Aureon name and logo are trademarks; see
[TRADEMARK.md](TRADEMARK.md).
