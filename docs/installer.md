# Aureon Installer

Aureon Installer is a branded Calamares 3.3 flow. It runs from the live desktop
and from the **Install Aureon Linux** GRUB entry.

## Flow

1. Welcome and requirements
2. Language and locale
3. Keyboard
4. **Installation profile** — Minimal, Standard, or Gaming
5. **Graphics driver** — Automatic/open, AMD, Intel, or NVIDIA proprietary (opt-in)
6. Disk selection and partitioning
7. Filesystem and optional encryption
8. User and hostname
9. Summary
10. Installation progress
11. Finish and reboot

The profile and driver pages are Calamares `packagechooser` modules. The stock
`contextualprocess` job writes `/etc/aureon/profile` and
`/etc/aureon/driver-choice`, removes optional gaming packages for Minimal and
Standard, and attempts the opt-in NVIDIA install. A network failure during the
NVIDIA step is logged and does not invalidate an otherwise successful install;
the system stays on nouveau and Welcome explains how to retry.

## Profiles

| Profile | Installed shape |
|---|---|
| Minimal | Plasma desktop, audio, networking, browser, essential tools, Software Center, Update Center |
| Standard | Minimal plus Control Center, Laptop Manager, Hardware Center, Performance Tuner, Network Manager, Backup, Recovery, System Cleaner, Welcome, Terminal |
| Gaming | Standard plus MangoHud, GameMode, GOverlay, Vulkan tools, DXVK, vkBasalt, Wine, Lutris, OBS |

Steam is never silently bundled. It is available from Gaming Center after the
NVIDIA/Valve license and 32-bit architecture implications are shown.

## Disk options

Calamares provides automatic and manual partitioning, GPT, UEFI/BIOS, ext4,
Btrfs, optional separate `/home`, swap file, and LUKS2 full-disk encryption.
Aureon does not replace Calamares' partitioner with a shell script.

## Post-install cleanup

The final job removes the live account, live sudo rule, live autologin, and the
live installer launcher; restores the Aureon GRUB defaults and theme; writes
`/etc/sddm.conf`; enables SDDM, NetworkManager, power-profiles-daemon,
AppArmor, and UFW; and keeps the installed user's profile marker.

## Verification

`scripts/validate-iso.sh` checks that the installer modules and branding are in
the squashfs. The install smoke test boots the ISO on a virtual GPT disk,
completes Calamares, and checks the installed system. Results are in
[`test-report.md`](test-report.md).
