# Aureon Linux Server

Headless edition of Aureon Linux on Debian 13 "trixie" (amd64). No desktop, no
KDE, no Calamares. Console and serial (ttyS0, 115200 8N1) are first-class.

**Status:** build scripts, installer and update tool are implemented and their
pure logic is unit-tested (`tests/test_server_install.py`). The ISO has **not
been booted and the installer has not been run end to end** — see
[server-test-plan.md](server-test-plan.md) for what remains to be verified.

## Contents

- Kernel `linux-image-amd64`, Intel/AMD microcode, the Debian firmware set for
  Wi-Fi and server NICs (`iso/packages.server.list`).
- OpenSSH server (**disabled until chosen at install**), Cockpit (+ storage,
  NetworkManager, Podman), Podman, UFW, fail2ban, unattended-upgrades, chrony,
  AppArmor, btrfs/xfs/ext4 tools, cryptsetup, smartmontools, lm-sensors, tmux, htop.
- Signed Aureon APT source with three mirrors (GitHub Pages, Canyon Lake CDN
  `/archive`, jsDelivr).

## Build

```
scripts/build-server-iso.sh        # Docker/Podman only; reuses aureon-builder
```

Output: `out/aureon-server-<version>-<codename>-amd64.iso` + `.sha256`. The inner
script validates every package name against trixie, compiles and unit-tests the
tools, and asserts the live image has no empty-password account, no autologin
and no `authorized_keys`.

## Live medium behaviour

- No autologin. tty1 and ttyS0 run a console menu (`aureon-live-console`):
  install, network setup (`nmtui`), root shell (requires typing `shell`),
  reboot, power off.
- Root and all accounts are locked; there are no default credentials.
- `ssh.service`, `ssh.socket` and `cockpit.socket` are masked in the live image.
- Boot menu: UEFI + BIOS (grub-mkrescue), serial console enabled.

## Installed system

- SSH and Cockpit are **off unless you opt in during installation**; there is no
  silent insecure SSH (key or password for a named admin only, root login
  disabled, see `config/server/etc/ssh/sshd_config.d/10-aureon.conf`).
- Cockpit logs in with the admin's own system account; no default credentials.
- Updates: [server-updates.md](server-updates.md). Installer: [server-install.md](server-install.md).
