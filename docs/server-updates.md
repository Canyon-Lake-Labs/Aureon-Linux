# Aureon Server updates

```
aureon-server-update [status] [--json]      # last known status, live package state
sudo aureon-server-update --check [--json]  # refresh APT metadata, verify sources
sudo aureon-server-update --apply [--security-only]
```

- Uses APT only. Sources: GitHub Pages, Canyon Lake CDN (`/archive`), jsDelivr
  — all signed by the Aureon archive key (`Signed-By` keyring); each source's
  `InRelease` is also re-checked with `gpgv` and reported.
- `--apply` first runs `apt-get -s --no-remove`; if the simulation would remove
  anything it installs nothing. It never removes packages, never changes the
  Debian release or sources. `--security-only` limits to Debian-Security origins.
- Status file for Cockpit/other tools: `/var/lib/aureon/update-status.json`
  (schema 1; keys: checked_at, refresh_ok, sources, packages, upgradable,
  security, reboot_required, last_apply, error).
- `aureon-server-update-check.timer` runs a daily metadata **check** (never an
  install). First boot runs one check (`aureon-server-firstboot.service`).
- Unattended **security** upgrades use Debian's `unattended-upgrades`
  (`/etc/apt/apt.conf.d/52aureon-unattended`): Debian-Security only, no
  automatic reboot. Disable with `systemctl disable --now unattended-upgrades`.
- Exit codes: 0 ok, 1 failure/lock held, 2 usage or not root.
