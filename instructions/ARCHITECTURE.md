# Aureon v1.2 architecture

## Base and boot

Debian 13 (trixie) → `debootstrap` → live squashfs (zstd) → GRUB hybrid
BIOS/UEFI → Plymouth → SDDM → Plasma 6 Wayland.

The ISO is a live image. Calamares unpacks the squashfs, installs GRUB, removes
live-only state, and restores Aureon defaults.

## Profiles

Three install profiles are represented by metapackages and a profile marker:

| Profile | Marker | Package set |
|---|---|---|
| Minimal | `/etc/aureon/profile` = `minimal` | Plasma desktop, audio, networking, browser, base tools |
| Standard | `standard` | Full Aureon apps, hardware tools, standard drivers |
| Gaming | `gaming` | Standard + gaming stack, Gaming Center, launcher integration |

The live ISO carries the superset. The installer stores the selected profile and
the post-install step removes gaming packages for Minimal/Standard or installs
the gaming metapackage for Gaming. A profile can be changed later from the
Control Center (with explicit package actions).

## Power management

One daemon owns policy at a time:

- Default: `power-profiles-daemon` + `upower`.
- Optional: TLP may be installed by the user; the Control Center warns about
  conflicts and never enables both.
- `thermald` is optional on supported Intel systems, not enabled by default.
- `auto-cpufreq` is not installed by default.

Aureon Laptop Manager reads `/sys/class/power_supply`, `/sys/class/backlight`,
`/sys/class/leds`, `upower`, `powerprofilesctl`, and `nmcli`. It changes only
values the kernel exposes as writable and uses the helper for privileged writes.

## Hardware and tuning

- Hardware Center reads `/proc`, `/sys`, `lspci`, `lsblk`, `smartctl`,
  `vulkaninfo`, `glxinfo`, `sensors`, `nvidia-smi`, and `powerprofilesctl`.
- Performance Tuner separates **monitoring** from **tuning**. CPU governors are
  only offered when `/sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors`
  exists. NVIDIA controls require `nvidia-smi` and only supported queries.
  AMD controls require `amdgpu` sysfs attributes. No undocumented voltage or
  frequency writes.
- Tuning is never applied at boot. Applying a profile requires confirmation and
  writes only validated values; reset-to-default restores captured values.

## Applications

`aureon-tools` provides `aureonlib` and the helper. Each app is a separate
Debian package depending on `aureon-tools` and PySide6 6.8.

New v1.2 apps:

- `aureon-control-center`
- `aureon-laptop-manager`
- `aureon-hardware-center`
- `aureon-performance-tuner`
- `aureon-network-manager`
- `aureon-backup`
- `aureon-recovery`
- `aureon-update-center` (successor to Update Manager)
- `aureon-system-cleaner`
- `aureon-terminal` (Konsole profile + launcher)

## Repositories

`Aureon-Linux` builds the OS and hosts the ISO/release. `software` builds the
applications and publishes the signed APT archive to its `gh-pages` branch.
No third repository.

## Security

AppArmor, UFW, signed APT metadata, LUKS2 installer option, opt-in proprietary
drivers, Flatpak sandboxing, no telemetry. Helper actions remain whitelisted.
