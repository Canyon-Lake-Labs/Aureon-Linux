# Updates and releases

## Versioning

`MAJOR.MINOR.PATCH`, with a lake-inspired codename per release.

- **Major** — may move to a new Debian stable base.
- **Minor** — features and applications without a base transition.
- **Patch** — image refreshes, security rollups, installer fixes.

Aureon 1.0 “Cascade” is based on Debian 13 (trixie). Aureon never upgrades the
Debian base release automatically; a base transition requires a deliberate,
tested release.

## Channels

| Channel | Purpose | Stability |
|---|---|---|
| **Stable** | Released images and the signed archive | Recommended |
| **Testing** | Release candidates; ISO artifacts from CI | May break |
| **Development** | Nightly builds, untested | Never for daily use |

Channel selection is per-repository (APT suite) and per-artifact (release tag).
Development artifacts are labelled `-dev` or `-rc` and are never published as
Stable.

## Automatic updates

`unattended-upgrades` is enabled for:

- Debian security updates for trixie.
- The signed Aureon archive.

It does **not** auto-install feature updates, NVIDIA drivers, Steam, or
third-party packages. Kernel updates are installed but not automatically
rebooted; reboot when convenient.

Configuration: `/etc/apt/apt.conf.d/50unattended-upgrades`.
Logs: `journalctl -u unattended-upgrades` and `/var/log/unattended-upgrades/`.

## Manual updates

```bash
aureon update --check
sudo aureon update --install
```

Or use **Update Manager**, or the classic commands:

```bash
sudo apt update
sudo apt upgrade
sudo apt full-upgrade
```

`full-upgrade` may install or remove dependencies; read the summary before
confirming. Reboot after a kernel, Mesa, or NVIDIA update.

## Update Manager

- **Updates** — list, check, install, full upgrade.
- **History** — `/var/log/apt/history.log`, rotated logs included.
- **Repositories** — every APT source and verification notes.
- **Verification** — `apt-get check`, `dpkg --audit`, simulated upgrade,
  signature check.
- **Rollback** — guidance for package repair, Btrfs snapshots, and kernel
  fallback.

## Release notes and advisories

Release notes live in [release-notes.md](release-notes.md). Security advisories
are published as GitHub Security Advisories for the affected repository and in
the release notes. There is no separate CVE feed at 1.0; Debian's security
tracker remains authoritative for Debian packages.

## Pinning and holds

If one package breaks your hardware, hold only that package:

```bash
sudo apt-mark hold <package>
sudo apt-mark unhold <package>
```

Avoid holding `linux-image-amd64` indefinitely; you will miss kernel security
fixes.

## Downgrades

Debian does not guarantee downgrades. Prefer reinstalling the previous version
from `snapshot.debian.org`, or roll back a Btrfs snapshot. The Update Manager
explains both and never performs an automatic rollback.
