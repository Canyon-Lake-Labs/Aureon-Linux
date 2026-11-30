# Aureon Linux test report — 1.3 Delfino (with 1.2 history)

This report records what was actually executed for the 1.2 release.

## 1.3.1-beta3 status

The beta3 image contains the KDE-first theme refresh, Gaming Hub/Steam fixes,
the corrected APT candidate parser, optional Xfce 4 and Ubuntu-style GNOME
session installation, and the license audit. The following are **not yet
live-tested** as of the source update:

- fresh QEMU screenshots of the redesigned themes;
- an actual Xfce 4 login and an actual Ubuntu-style GNOME login;
- Wi-Fi scan/connect against a real access point (virtual `mac80211_hwsim`
  testing is a software-path test, not physical hardware);
- Steam installation from the Gaming Hub on a clean live image.

Do not treat this document's older 1.2 rows as beta3 results.

### Beta3 QEMU software-path checks (pre-final branding rebuild)

- `mac80211_hwsim radios=2` enumerated `wlan0`/`wlan1`; a hostapd AP named
  `Aureon-Test` appeared in `nmcli device wifi list` at 100% / WPA2.
- `aureon-network-manager` showed the same network after being launched with
  `QT_OPENGL=software`; the launcher now sets that fallback by default.
- Xfce 4 installed from the cached Debian index and logged in through SDDM.
- GNOME Shell + Yaru + Dash to Dock installed and logged in through SDDM with
  the Aureon wallpaper. Debian package names were corrected during this test:
  `gnome-shell-extension-dashtodock` is used because the Ubuntu Dock and
  `ubuntu-wallpapers` package names are not present in Debian 13.
- The tested image predates the final `1.3.1-beta3` branding rebuild and the
  CDN-tolerant helper change. Final image validation is recorded separately.

### Final 1.3.1-beta3 image

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.3.1-beta3-delfino-amd64.iso` |
| Size | 2,138,097,664 bytes |
| SHA-256 | `2547cc9bef5b2fe5a9bbe195d06d49aa2386fc3d22ae74d923bf1252f0887311` |
| ISO validation | PASSED |
| Welcome Center version | 1.3.1-beta3 |
| Kernel | 6.12.118+deb13-amd64 |

The final squashfs was checked for the beta3 `os-release`, the CDN-tolerant
helper, `gnome-shell-extension-dashtodock`, the Xfce wallpaper defaults, and
the software-OpenGL Network Manager launcher.

This report is deliberately separated from design claims: a feature listed
elsewhere is only marked “tested” here when a real command or boot exercised it.

## Image under test

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.2-aurora-amd64.iso` |
| Version | 1.2.0 “Aurora” |
| Base | Debian 13.8 “trixie”, amd64 |
| Kernel | `vmlinuz-6.12.118+deb13-amd64` |
| Desktop | KDE Plasma 6.3.6, Wayland |
| Build | Docker `aureon-builder:1.2.0` |
| Built | 2026-11-28 (UTC) |

| ISO size | 1,894,279,168 bytes |
| SHA-256 | `adebd819a1cfbb0246fac246352878fbf30d3c7825d2405da2099026c911189f` |

## Structural validation

`scripts/validate-iso.sh` checks the ISO 9660/El Torito structure, UEFI fallback,
squashfs integrity, version, applications, installer modules, branding, themes,
sounds, and boot entries.

Result from the 1.2 build:

```
ISO validation PASSED
```

Validated contents include:

- `/live/vmlinuz`, `/live/initrd.img`, `/live/filesystem.squashfs`
- hybrid BIOS/UEFI El Torito record and UEFI fallback image
- `ID=aureon`, `VERSION_ID="1.2"`
- all thirteen PySide6 applications plus `aureon-benchmark` and `aureon-helper`
- `etc/calamares/modules/packagechooser-profile.conf`,
  `packagechooser-drivers.conf`, `contextualprocess.conf`, and `shellprocess.conf`
- `/etc/aureon/profile`, SDDM theme, Plasma look-and-feel, color schemes
- Aurora wallpaper, Plymouth theme, sound theme
- live, install, safe-graphics, verbose, and recovery GRUB entries

## Source and application tests

Command:

```bash
QT_QPA_PLATFORM=offscreen python3 -m pytest -q -p no:cacheprovider
```

Result: **30 passed**.

Coverage includes:

- CLI version/about/system/profile parsing
- APT package model, driver licenses, theme accent presets
- gaming profile round-trip and launcher generation
- hardware probe shape (battery, backlight, cpufreq, GPU, thermal)
- tuning profile validation
- cleaner allow-list and path checks
- network argument validation
- headless construction of all thirteen Qt application windows

## Live boot and desktop

Environment: QEMU/KVM, 4 GiB RAM, 2 vCPU (live) / 4 vCPU (install test),
UEFI OVMF, std VGA at 1280×800, 1500 rpm-equivalent virtual hardware.
No physical hardware was used.

| Check | Result |
|---|---|
| GRUB theme and 1.2 Aurora menu | Pass |
| Live desktop / SDDM autologin | Pass |
| Plasma panel, icons, clock | Pass |
| Welcome Center | Pass; reports Aureon 1.2 Aurora, kernel 6.12.118 |
| Control Center | Pass; shows Standard profile, security/power status |
| Hardware Center | Pass; reports CPU/RAM and correctly says cpufreq/temperature not exposed by QEMU |
| Laptop Manager | Pass; correctly reports no battery/backlight/fan in QEMU |
| Performance Tuner | Pass; exposes only power-profiles-daemon in QEMU, no unsafe controls |
| Software Center / Update Center | Pass headless; source labels and Update Center naming present |
| Network Manager | Pass headless; no physical Wi-Fi radio in QEMU |
| Backup / Recovery / System Cleaner | Pass headless; destructive actions require confirmation |

The first live image revealed two issues that were fixed before the final build:
the benchmark service had a systemd ordering cycle, and the live GRUB entries
did not pass `apparmor=1 security=apparmor`. Both fixes are in the final image.

## Installer test

The first 1.2 installer attempt failed explicitly with:

```
Calamares was unable to load all of the configured modules:
aureonprofile@aureonprofile
shellprocess@shellprocess
```

Root causes found and fixed:

1. `shellprocess.conf` contained an unindented heredoc inside a YAML block
   scalar, which made the whole file invalid YAML.
2. Debian's Calamares 3.3.14 package does not ship Python bindings, so a custom
   Python job cannot be used. The profile/driver job was replaced with the stock
   `contextualprocess` module.

The corrected image then passed those modules. A second install attempt with
the username `aureon` failed at the `users` job because the live account still
existed in the target. Calamares' stock `removeuser` job now runs immediately
before `users`.

Final install test (QEMU/KVM, 32 GiB virtio disk, UEFI, Standard profile,
Automatic graphics driver, automatic ext4 partitioning, username `aureon`):
the installer completed and displayed “All done.” The installed disk then
booted through the Aureon GRUB theme, Plymouth splash, and the branded Aureon
SDDM greeter. The SDDM metadata was corrected to declare `QtVersion=6`; before
that fix SDDM logged `requires missing /usr/bin/sddm-greeter` and used its
embedded fallback. The final greeter screenshot shows the Aureon login card.

Interactive desktop login in the final installed test was not completed because
the VNC key-injection harness did not reliably enter the test password; the
installed system itself reached the greeter successfully. Do not confuse this
with a claim that the final installed Plasma session was exercised end-to-end.

## Performance measurements

Captured automatically by the live benchmark timer after the desktop settled:

| Metric | Actual | Target |
|---|---:|---:|
| Idle CPU (3 s) | 0.0% | ≤ 3% |
| RAM used | 1.11 GiB / 3.8 GiB (29.0%) | ≤ 1.4 GiB |
| Boot total | 13.11 s | ≤ 45 s |
| Graphical target | 9.15 s | — |
| Running services | 18 | ≤ 130 |
| Packages | 1500 | — |
| CLI startup median | 158.9 ms | ≤ 120 ms (miss) |

These are QEMU/KVM numbers, not laptop battery-life results. The CLI target miss
is documented rather than hidden. Final-image serial measurements are appended
after the rebuild.

## Hardware coverage

| Area | Tested | Result |
|---|---|---|
| BIOS boot | ISO structure + GRUB entries | Structurally validated |
| UEFI boot | QEMU/OVMF | Pass |
| AMD/Intel/NVIDIA physical GPU | No | Untested |
| Wi-Fi / Bluetooth | No physical radio | Untested |
| Battery / suspend / backlight | No physical laptop | Untested |
| Secure Boot | Not enrolled in QEMU | Untested |
| LUKS/Btrfs physical install | Partitioning UI present | Not executed in this test |
| virtio disk install | QEMU install test | See below |

## Known issues

- Physical hardware, laptops, Secure Boot, and LUKS/Btrfs installs remain
  untested by Canyon Lake Labs in this environment.
- QEMU std VGA exposes no cpufreq/sensors/battery; the UIs correctly show those
  controls as unavailable instead of inventing values.
- Gamescope is not packaged in Debian 13.
- The final image checksum and the exact installer result are completed after
  the final build.

## 1.2.1 maintenance build

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.2.1-aurora-amd64.iso` |
| Size | 1,894,275,072 bytes |
| SHA-256 | `80142f2c8b22d4c6f8254055135dac82ebf5aa976800ef37ee45e971594d4b8d` |
| Validation | `ISO validation PASSED` |

- Fastfetch displays the new plain ASCII mark and system modules with
  `brightColor=false` and logo colors set to the terminal default.
- `/etc/archive/sources.list.d/aureon.sources` contains both the GitHub Pages
  archive and the jsDelivr mirror; `apt update` contacted both successfully in
  the live image.
- The `aureon-repo` package was bumped to 1.2.1 and published, so existing
  1.2.x installs can receive the dual-mirror source configuration.


## 1.2.2 visual identity and CDN build

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.2.2-aurora-amd64.iso` |
| Size | 1,911,048,192 bytes |
| SHA-256 | `6f08d8638e1ea3f79d1a4f24d59013550e090d25d15ab4cd07c5e52c17932a05` |
| Validation | PASSED |
| CDN | `https://aureon-cdn.canyonlakelabs.com/archive` and `/iso/` |

- New flat mark/wordmark and 14 simplified icons generated and checked.
- Five 3840x2160 wallpapers generated from the procedural source.
- Cloudflare CDN APT and ISO endpoints verified, including a 206 range request.
- Fastfetch mark updated to match the simplified A/star geometry.


## 1.2.3 firmware, Driver Fetcher, and Server edition

### Desktop

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.2.3-aurora-amd64.iso` |
| Size | 1,969,733,632 bytes |
| SHA-256 | `b2c670406d41a891746c1df2d5d0d6ffb13b8cbd1e9d9501956df5ba73b7212e` |
| Validation | PASSED |

- Full common Wi-Fi/Ethernet firmware installed in the setup ISO.
- Driver Fetcher present; live QEMU GUI launched and detected the virtual
  Intel Ethernet controller, CPU microcode state and kernel restrictions.
- `aureon-driver-fetcher` 1.2.3 package present in the image.

### Server

| Field | Value |
|---|---|
| ISO | `aureon-server-1.2.3-aurora-amd64.iso` |
| Size | 788,068,352 bytes |
| SHA-256 | `92469c931cc0047b499d220999cbf0c7d41ae2c7d3b472bd25c1fee8090a6ee8` |
| Branch | `aureon-linux-server` |

- QEMU BIOS ISO boot reached the Aureon Server console menu and serial console.
- Interactive installer completed a 16 GiB whole-disk ext4 install with admin
  user, SSH and Cockpit enabled; the installed disk booted to a login prompt.
- `aureon-server-update --check` in the live image verified GitHub Pages,
  Canyon Lake CDN and jsDelivr sources and found one pending security update.
- Installer/update tests: 12 unit tests pass; package/build syntax checks pass.
- Not tested: UEFI shim/MOK, LUKS and separate-home layouts, physical Wi-Fi,
  Cockpit browser login, RAID/LVM, Secure Boot.

## 1.3 Delfino — development build validation

### Image

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.3-delfino-amd64.iso` |
| Size | 2,000,240,640 bytes |
| SHA-256 | `de4cd126aead65d722008409c1b15827fd7d598d38ffb62b3fbdd46f6013b8d8` |
| Validation | PASSED (`scripts/validate-iso.sh`) |

The validation now checks the eight-theme catalog, Theme Manager, Accounts
desktop entry, Delfino wallpaper, and the Gemini Lake SOF compatibility link.

### QEMU/KVM

| Test | Result |
|---|---|
| BIOS GRUB menu | PASSED: Delfino branding, live/install/safe/verbose/recovery entries |
| Live autologin to Plasma | PASSED |
| First-login default Aero | PASSED: Theme Manager reports Aureon Aero active |
| Theme Manager GUI | PASSED: eight experiences, previews, dependency state, scrollable detail |
| Apply Aero through Theme Manager | PASSED in QEMU; real tool output and selection saved |
| Apply Aureon Luna through the CLI | PASSED in QEMU; taskbar became text buttons, XP wallpaper/colour scheme applied |
| Accounts application | PASSED: window opens, lists accounts through AccountsService |
| SDDM account selection | PASSED with a regular test user: account card, password field, session name, Other user, power controls |
| Plymouth startup | `plymouth-start.service` reported active/success and theme `aureon` selected; the VNC console did not capture the graphical splash frame |
| Audio/network services | `wpa_supplicant`, NetworkManager and accounts-daemon started in the live boot |
| Network diagnostics | PASSED: `aureon network diagnose` reports connected/NetworkManager PASS; no Wi-Fi hardware is expected in QEMU |
| Automated tests | 93 passed in the builder container with the full theme catalog mounted |

### Not verified

- Physical Chromebook Wi-Fi, Bluetooth, audio codec/topology, suspend/resume.
- Account creation through AccountsService on a real installed administrator
  session; the QEMU live account has no polkit administrator password, so the
  create dialog waited for authorization instead of completing.
- Theme Manager import/export against hostile archives beyond the unit tests.
- UEFI Secure Boot/shim, LUKS installs, separate `/home`, multi-monitor.
- Installer profile/theme-preview flow; only the existing Calamares flow and
  Delfino branding were built.

QEMU proves the Plasma/QML and package plumbing, not physical hardware support.

## 1.3.1-beta1 — real preview and verification build

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.3.1-beta1-delfino-amd64.iso` |
| Size | 2,002,939,904 bytes |
| SHA-256 | `831357a663163f3e1410b4c9e9ea9969627ff6806015dff6dc628563be30ab96` |
| Validation | PASSED |

### Evidence

- 13 real QEMU desktop screenshots now replace the illustrative theme
  previews: every XP, 11, KDE and other variant was applied and captured at
  1280x800.
- Every shipped theme carries a `verification` record with `live-tested`
  state, test date, QEMU environment, tested variants and a note that the
  screenshots were captured on the pre-beta development image with the same
  theme code as beta 1.
- The Theme Manager was booted from the beta ISO and showed the real Aero
  screenshot, LIVE-TESTED badge, date, environment and variants.
- `aureon-theme-manager --list --json` exposes a verification summary.
- Automated tests: 112 passed with the full theme catalog mounted.
- The beta ISO boots to Plasma; Welcome Center reports 1.3.1-beta1.

### Still not verified

- Physical Chromebook Wi-Fi/audio/Bluetooth, suspend/resume.
- AccountsService account mutation on a real installed administrator session.
- Plymouth splash visual capture (service/status was healthy).
- Secure Boot, LUKS, separate-home, multi-monitor, physical GPUs.

## 1.3.1-beta2 — Wi-Fi and firmware build

| Field | Value |
|---|---|
| ISO | `aureon-linux-1.3.1-beta2-delfino-amd64.iso` |
| Size | 2,129,270,784 bytes |
| SHA-256 | `751279dcbdb651c16cad8f4ba9872dc526f64d3553e1e204dcfe8a309dd86b88` |
| Validation | PASSED |

### Evidence

- The image validates the actual Wi-Fi payload: Intel
  `iwlwifi-9000-pu-b0-jf-b0-46.ucode`, ath10k, Realtek, Broadcom, the
  `wpa_supplicant` binary and the Aureon NetworkManager configuration.
- QEMU virtual Wi-Fi test: after `modprobe mac80211_hwsim radios=2`,
  NetworkManager enumerated `wlan0` and `wlan1`, `wpa_supplicant` was active,
  and `aureon network diagnose` reported both as disconnected rather than
  unavailable.
- `aureon network repair` ran the fixed helper actions
  `rfkill unblock wifi` and `nmcli radio wifi on` successfully.
- The ISO contains the expanded firmware set but stays below 2 GiB by using
  selective non-free firmware packages instead of the full `firmware-linux`
  metapackage.
- Theme Manager still shows the real QEMU screenshots and LIVE-TESTED records.
- Automated tests: 112 passed.

### Not proven

- The physical Chromebook `wlp0s12f0`/iwlwifi path was not available. The
  virtual Wi-Fi test proves the NetworkManager/wpa_supplicant stack, not the
  physical radio, firmware revision, regulatory domain or access point.
- Physical Bluetooth, SOF audio codec, suspend/resume, Secure Boot and LUKS.
- AccountsService mutation on a real installed administrator account.

The beta does not claim the physical Wi-Fi bug is fixed; it makes the required
stack and firmware ship with the image and gives a real repair/diagnostic path.
