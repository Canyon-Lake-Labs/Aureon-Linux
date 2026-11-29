# Clean-room functional specifications

These specifications describe original Aureon behavior on Debian 13. They were written from observable product behavior and the license audit in `mainstream-audit.md`. They contain no upstream code, text, identifiers, or configuration. Upstream names appear only as behavior references. Nothing described here has been imported. All tool names, flags, and paths below are Aureon-original and proposed.

Conventions: Aureon tools log to the systemd journal under their own identifier. State lives under `/var/lib/aureon/`. Machine config lives under `/etc/aureon/`. Per-user config lives under `~/.config/aureon/`. Exit code 0 means success, 1 means a handled failure, 2 means a usage error, and 3 means a precondition was not met.

---

## A. Installer / first-boot flow

Behavior references: Ubuntu subiquity, Mint live-installer, Pop installer, elementary installer, Kali installer, MX installer.

### Original behavior

- The installer runs from the live session as the `aureon-installer` tool with a graphical front-end. A non-interactive mode reads an answers file and runs the same engine.
- Stages run in a fixed order: language and keyboard, network, disk selection, account creation, review, install, first-boot hand-off. The review stage is a hard gate. No disk write happens before the user confirms it.
- Disk selection offers "erase disk" and "manual layout". UEFI systems get an EFI system partition, and BIOS systems get a BIOS boot layout. Existing data is listed by partition label and size before confirmation.
- Install copies the live image to the target, writes the bootloader, regenerates the initramfs, and records an install manifest.
- The first boot starts `aureon-firstboot.service` once. It applies hostname, locale, and hardware fixes, then launches the welcome checklist (area G). It disables itself on success.

### CLI flags (`aureon-installer`)

- `--answers FILE`: run non-interactively from the answers file.
- `--dry-run`: validate and print the planned disk operations, writing nothing.
- `--target DEVICE`: preselect the target disk (it still requires review confirmation unless `--yes` is given).
- `--yes`: skip the interactive review gate (non-interactive only, and refused if the target holds mounted filesystems).
- `--log-level LEVEL`: debug, info, warn, or error.
- `--resume`: continue after a recoverable failure using the saved stage state.

### Config and state paths

- `/etc/aureon/installer.conf`: defaults, such as default session and offline mode.
- `/var/lib/aureon/installer/state`: the stage checkpoint.
- `/var/log/aureon/installer.log`: the install log, copied to the target system.
- `/var/lib/aureon/install-manifest`: the final record of choices, in the installed system.

### D-Bus and systemd interactions

- Uses systemd-logind to inhibit sleep and shutdown during the install stage.
- Queries NetworkManager over D-Bus for connectivity, and Wi-Fi credentials entered in the installer are handed to it.
- Uses UDisks2 over D-Bus for disk enumeration and polkit for privilege checks.
- Uses timedated and localed over D-Bus for the target locale and time zone where available.
- `aureon-firstboot.service` is ordered after `network-online.target` but must not block boot if the network is absent (a timeout applies).

### Failure states

- No eligible disk: the disk stage shows a blocking message and no write occurs.
- Target smaller than the image: blocked at review with required and available sizes.
- Network lost during an online step: the step retries, then falls back to offline mode if the installed payload is complete, otherwise it stops with the `--resume` hint.
- Bootloader write failure: the installer leaves the target unbootable but flagged. It offers a repair action and keeps the log.
- Power loss mid-install: on the next live boot, the state file is detected and offers resume or wipe.
- First-boot service failure: the system still reaches a login screen, the failure is journaled, and the service retries once on the next boot.

### Acceptance tests (Debian 13)

- [ ] `aureon-installer --dry-run --target /dev/vdb` in a VM prints the plan and leaves the disk's partition table byte-identical.
- [ ] Declining at the review screen leaves the disk unmodified.
- [ ] A UEFI VM boots the installed system. A BIOS VM boots with the BIOS layout.
- [ ] Non-interactive install from an answers file reaches the login screen with no prompts.
- [ ] `--yes` is refused when the target has a mounted filesystem (exit 3).
- [ ] Killing the installer during the install stage and rerunning with `--resume` completes without repartitioning.
- [ ] Unplugging the network mid-install in an offline-capable image still completes.
- [ ] After the first boot, `aureon-firstboot.service` is inactive and disabled, and the welcome checklist appeared once.
- [ ] `/var/lib/aureon/install-manifest` exists on the installed system and lists the chosen session.

---

## B. ISO / live build pipeline

Behavior references: Pop iso, elementary os, MX build-iso-mx, Debian live-build.

### Original behavior

- `aureon-build-iso` builds a bootable hybrid ISO from a declarative profile. Stages: bootstrap a Debian 13 root, apply package lists, apply Aureon overlay files, build the squashed live filesystem, assemble the bootloader (UEFI and BIOS), and produce the ISO plus manifest and checksums.
- Each stage is idempotent and cached. A change in inputs invalidates that stage and the later ones.
- Output includes the ISO, a package manifest (name and version), a SHA-256 checksum file, and a build record with the profile hash and timestamp.
- Builds are reproducible within the limits of package mirror snapshots. A pinned snapshot timestamp is supported.

### CLI flags (`aureon-build-iso`)

- `--profile NAME`: the profile to build (for example KDE default, or a variant).
- `--output DIR`: the destination directory.
- `--snapshot TIMESTAMP`: pin the Debian mirror snapshot.
- `--stage NAME`: run one named stage only.
- `--clean`: discard the cache before building.
- `--no-sign`: skip signing (development only).
- `--jobs N`: parallelism for compression.

### Config and state paths

- `/etc/aureon/build/profiles/`: profile definitions (package lists, overlay locations, default session).
- `/var/cache/aureon/build/`: stage caches.
- `/var/lib/aureon/build/records/`: build records.
- The build requires root or a user namespace and refuses to run on a mounted live target.

### D-Bus and systemd interactions

- Does not require D-Bus. For long builds it can run as a transient systemd unit via the systemd manager, so the build survives terminal disconnect.
- Inside the image, the live session enables the autologin live user and the installer launcher (area A). Services not needed in live mode are masked in the image, not at build time on the host.

### Failure states

- Mirror unreachable: the bootstrap stage fails with the mirror URL and retries up to a limit, and the cache stays valid.
- Package unavailable at the snapshot: the build stops and lists the missing packages.
- Out of disk space: the build checks the free space estimate up front and stops before the filesystem build.
- Signing key missing: fails unless `--no-sign` is given.
- Interrupted build: the next run resumes from the last complete stage.

### Acceptance tests (Debian 13)

- [ ] A default build produces an ISO, manifest, checksum file, and build record in `--output`.
- [ ] `sha256sum -c` on the checksum file passes.
- [ ] The ISO boots in a UEFI VM and in a BIOS VM to the live desktop.
- [ ] Two builds with the same profile and `--snapshot` produce identical manifests.
- [ ] Changing one overlay file reruns only the overlay stage and the later stages (visible in the log).
- [ ] Interrupting during the compression stage and rerunning resumes without re-bootstrapping.
- [ ] A build with an unreachable mirror exits with 1 and keeps the cache.
- [ ] The manifest lists no package outside Debian's archives and Aureon's own repo.

---

## C. Update manager

Behavior reference: generic update-manager behavior from released desktop products. No source code was consulted.

### Original behavior

- `aureon-update` provides a tray indicator, a window, and a CLI. It checks for updates on a timer, never installs without a user action unless the user enables automatic security updates.
- Updates are grouped into lanes: security, recommended, kernel, and other. Each entry shows package, old and new version, and its lane. Users can defer a package for a chosen period or pin it.
- Kernel updates are never bundled with the default "apply all" action. They need a separate confirmation and keep at least one previous kernel installed.
- A pre-flight check refuses to run if the package database is locked, disk space is low, or the system is on battery below a threshold.
- A scheduled apply may be staged for the next reboot, and the manager then shows a "restart required" state until done.
- Failures roll up to a single readable message with a link to the log.

### CLI flags (`aureon-update`)

- `--check`: refresh and list available updates, exit 0 if none and 10 if some exist.
- `--apply [LANE]`: apply a lane, or all lanes except kernel.
- `--defer PACKAGE --days N`: defer a package.
- `--pin PACKAGE` / `--unpin PACKAGE`.
- `--json`: machine-readable output.
- `--reboot-if-needed`: reboot only after a successful apply, and only when confirmed.

### Config and state paths

- `/etc/aureon/update.conf`: check interval, automatic security updates on or off, battery threshold, kernels to keep.
- `/var/lib/aureon/update/deferrals`: deferral and pin records.
- `/var/log/aureon/update.log`.
- `~/.config/aureon/update-ui.conf`: per-user UI choices.

### D-Bus and systemd interactions

- `aureon-update-check.timer` triggers `aureon-update-check.service`, which runs the refresh as root.
- The UI talks to a root helper over the system bus, and polkit authorizes each apply action.
- Takes a logind inhibitor lock during apply.
- Reads `/run/reboot-required` as the signal for restart-required, and shows it through the tray indicator.
- Honors metered connections reported by NetworkManager by skipping the automatic refresh.

### Failure states

- Database locked: wait with a bounded timeout, then report who holds the lock.
- Mirror error: keep the last known list and mark it stale with its timestamp.
- Broken dependency set: stop, make no partial change, and offer a repair action.
- Apply interrupted: the next start detects an incomplete state and offers completion.
- Low battery or low disk: refuse with a clear reason.

### Acceptance tests (Debian 13)

- [ ] `aureon-update --check` exits 10 when a test package has a pending update and 0 otherwise.
- [ ] `--json` output parses and includes lane, old version, and new version.
- [ ] A kernel update is excluded from `--apply` with no lane, and is installed only by `--apply kernel`.
- [ ] After a kernel apply, at least one previous kernel remains installed.
- [ ] A deferred package disappears from the default list until its deferral expires.
- [ ] With the package manager locked by another process, the tool reports the lock holder and exits 1.
- [ ] On a metered connection, the timer-driven check does nothing (journal shows the skip).
- [ ] After an apply that touches the libc package, the indicator shows restart required.

---

## D. Software / package center

Behavior references: Mint mintinstall, MX package installer.

### Original behavior

- `aureon-software` is a graphical store and CLI front-end over Debian packages and, when enabled, Flatpak.
- Browse by category, search by name and description, and view details: description, size, version, and **origin** (Debian, Aureon repo, or Flatpak). Third-party origins show a visible badge.
- Installs are queued and run one at a time. Removal shows reverse dependencies before confirmation.
- A "popular" or curated view is read from an Aureon-maintained list, and entries not available in the configured sources are hidden, not shown as errors.
- Ratings and reviews are out of scope.

### CLI flags (`aureon-software`)

- `search TERM`, `info PACKAGE`, `install PACKAGE`, `remove PACKAGE`.
- `--origin debian|aureon|flatpak`: restrict to one origin.
- `--json`.
- `--simulate`: show what would change without changing it.
- `--assume-yes`: skip confirmation (CLI only).

### Config and state paths

- `/etc/aureon/software.conf`: enabled origins, the curated list location.
- `/usr/share/aureon/software/curated/`: curated lists (Aureon-authored).
- `/var/lib/aureon/software/queue`: pending operations.
- `~/.config/aureon/software.conf`: per-user choices, such as hidden categories.

### D-Bus and systemd interactions

- Package operations go through a root helper authorized by polkit. Flatpak operations use the Flatpak system helper.
- Publishes progress as D-Bus signals so the update manager and the store avoid running simultaneous package operations. They share a single lock.
- Respects NetworkManager connectivity state before downloads.

### Failure states

- A package vanished from the mirror: it is shown as unavailable and the install is rejected with the reason.
- Conflicting packages: the plan lists the conflicts and requires an explicit choice.
- Flatpak disabled or missing: Flatpak results are hidden with a one-line hint to enable it.
- Interrupted install: the queue is retained, and the user can retry or cancel.

### Acceptance tests (Debian 13)

- [ ] `aureon-software search editor --json` returns results, and each has an origin field.
- [ ] `install --simulate` of a package with dependencies changes nothing (package database status is identical before and after).
- [ ] Removing a package that others depend on lists the dependents and requires confirmation.
- [ ] With Flatpak not installed, no Flatpak results appear and no error dialog is shown.
- [ ] Starting a store install while the update manager is applying results in a queued state, not a lock error.
- [ ] A curated entry that is absent from every enabled origin is not displayed.

---

## E. Desktop layouts and theme switching

Behavior references: Zorin desktop themes, Mint mintdesktop, Kali themes, Ubuntu Yaru, and MX Plasma defaults. All are GPL/CC-BY-SA and were used only as behavior references.

### Original behavior

- Aureon ships original theme sets (light, dark, and accent variants) and a small set of layouts: traditional (bottom panel), compact (top panel), and a launcher-centered layout. All artwork, icons, and style definitions are Aureon-authored. Nothing is copied from the referenced projects (including CC-BY-SA icon sets).
- A layout is a recorded set of panel, launcher, and window-button choices. A theme is a recorded set of color scheme, widget style, icon set, and cursor choices.
- Applying a theme or layout to the **current** session is allowed only where the desktop supports live changes safely (colors, icons, cursors). Layout changes that need a different shell or session are staged (area H).
- Each change is recorded so the user can revert to the previous state with one action.

### CLI flags (`aureon-theme`)

- `list themes|layouts`.
- `apply-theme NAME [--variant light|dark] [--accent NAME]`.
- `apply-layout NAME`.
- `revert`: return to the previous recorded state.
- `status`: show the current and staged choices.
- `--json`.

### Config and state paths

- `/usr/share/aureon/themes/` and `/usr/share/aureon/layouts/`: shipped definitions.
- `~/.config/aureon/appearance.conf`: current and previous choices.
- `/etc/aureon/appearance-defaults.conf`: system defaults used for new users.

### D-Bus and systemd interactions

- Plasma live changes use the desktop's own settings interfaces over the session bus. GNOME-style and XFCE sessions use their own settings stores.
- Dark/light changes also publish the freedesktop appearance setting so applications follow.
- A per-user `aureon-appearance.service` reapplies recorded choices at login.

### Failure states

- Theme definition missing or invalid: the change is rejected, and the current state is unchanged.
- Choice not supported by the running session: reported as "staged for next login", never silently ignored.
- Reapply failure at login: the system defaults are used and a notification is shown.

### Acceptance tests (Debian 13)

- [ ] `aureon-theme list themes` prints at least the light and dark variants.
- [ ] `apply-theme X --variant dark` changes the running Plasma session's color scheme without logout.
- [ ] `revert` restores the previous values, and `status` agrees.
- [ ] Applying a layout that needs another session reports "staged", and the running session is visually unchanged.
- [ ] Deleting a theme definition and then applying it exits 1 and leaves `appearance.conf` byte-identical.
- [ ] A fresh user receives `/etc/aureon/appearance-defaults.conf` values at first login.
- [ ] A license scan of the shipped theme and icon assets shows only Aureon-authored or explicitly licensed-for-redistribution content.

---

## F. Power / performance tuning

Behavior reference: Pop!_OS system76-power (GPL-3.0, clean-room behavior only). No scheduler component is in scope.

### Original behavior

- `aureon-power` exposes three profiles: **battery**, **balanced**, **performance**. Exactly one is active. The active profile persists across reboots.
- A profile is a bundle of settings: CPU frequency governor and energy preference, platform profile where the firmware exposes one, GPU power preference where supported, and disk and PCIe power-management hints. Settings the hardware does not support are skipped and reported, not treated as errors.
- Optional automatic switching: balanced on AC, battery below a configurable charge level, with manual choice always overriding automation until the next power-source change.
- A separate optional foreground-priority behavior raises scheduling priority for the focused application and lowers it for known background maintenance work. It is off by default, uses only standard kernel scheduling interfaces, and never touches processes owned by other users.

### CLI flags (`aureon-power`)

- `get`: print the active profile.
- `set battery|balanced|performance`.
- `status [--json]`: profile plus applied and skipped settings.
- `auto on|off`: toggle automatic switching.
- `foreground-boost on|off`.

### Config and state paths

- `/etc/aureon/power.conf`: auto-switch thresholds, per-profile overrides.
- `/var/lib/aureon/power/profile`: the persisted profile.
- `/etc/aureon/power/exclusions`: process names that are never reprioritized.

### D-Bus and systemd interactions

- `aureon-power.service` owns a system bus name and applies the profile. Changes require polkit authorization, and active local sessions get a default allow for set.
- Subscribes to UPower for AC and battery events.
- Emits a D-Bus signal on profile change so the desktop indicator updates.
- Coexists with TLP or power-profiles-daemon by refusing to start if either is active, and says which one in the journal.

### Failure states

- Unsupported platform profile: the setting is skipped, and `status` lists it as skipped with the reason.
- Conflicting power daemon running: the service refuses to start and the CLI reports the conflict.
- Write failure to a kernel interface: the profile is partially applied, `status` shows exactly which settings failed, and exit code 1.
- Corrupt persisted profile: falls back to balanced.

### Acceptance tests (Debian 13)

- [ ] `aureon-power set performance` followed by `get` prints performance, and it persists after a reboot.
- [ ] `status --json` lists applied and skipped settings, and in a VM, hardware-only settings appear as skipped.
- [ ] With `auto on`, unplugging AC (or simulating via UPower test tools) selects battery below the threshold, and a manual `set` holds until the next power-source change.
- [ ] Starting the service with TLP active fails with a journal entry naming TLP.
- [ ] A non-privileged user without an active local session gets an authorization failure on `set`.
- [ ] With foreground-boost on, the focused application's scheduling priority is raised, and processes of other users are unchanged.

---

## G. Welcome / first-run checklist

Behavior reference: generic first-run checklist behavior. No license-unverified source was consulted.

### Original behavior

- `aureon-welcome` launches once after the first login and can be reopened from the application menu. It shows a checklist whose items each have a status: pending, done, or skipped.
- Items: connect to the network, run the first update (area C), choose appearance and desktop session (areas E and H), install drivers where detected (GPU, Wi-Fi), enable optional repositories, create a system snapshot or backup point if a tool is installed, and open documentation.
- Each item opens the matching Aureon tool and, when it can, detects completion on its own (for example, no updates pending).
- A "don't show at startup" option is stored per user.

### CLI flags (`aureon-welcome`)

- `--force`: show even if already completed.
- `--list`: print the items and their status.
- `--reset`: mark all items pending.
- `--json`.

### Config and state paths

- `~/.config/aureon/welcome.state`: item status and the show-at-startup flag.
- `/usr/share/aureon/welcome/items.d/`: item definitions (Aureon-authored), so packages can add items.
- `/etc/aureon/welcome.conf`: system-wide enable or disable, for example in managed images.

### D-Bus and systemd interactions

- Started by an XDG autostart entry, not a system service.
- Queries NetworkManager for connectivity and the update manager's bus interface for pending updates. Listens for their signals to refresh item status live.
- Does not require root. Privileged steps are done by the tools it launches.

### Failure states

- An item's tool is not installed: the item is hidden, not failed.
- Detection unavailable (for example, no network): the item stays pending with an explanatory note.
- Corrupt state file: it is backed up under a new name and the checklist restarts.

### Acceptance tests (Debian 13)

- [ ] A fresh user's first login shows the checklist, and the second login does not.
- [ ] `aureon-welcome --list --json` returns every item with a status.
- [ ] Completing the update through `aureon-update` flips the update item to done without reopening the welcome window.
- [ ] Removing the snapshot tool package hides its item and leaves the others unchanged.
- [ ] Setting the system-wide disable flag in `/etc/aureon/welcome.conf` suppresses the autostart for new users.
- [ ] `--reset` followed by `--list` shows all items pending.

---

## H. Desktop session policy

KDE Plasma is the default session. XFCE 4 and an Ubuntu-style GNOME session are optional sessions.

### Original behavior

- The default image installs Plasma only. XFCE 4 and GNOME sessions are installed on demand as named feature sets (via the software center or `aureon-session`), each as a single removable unit.
- The Theme Manager (`aureon-theme`, area E) **never pretends to switch a running session.** Choosing a different session stages it as the default, shows a clear "takes effect after you log out or reboot" message with Log out and Reboot buttons, and leaves the current session untouched.
- The staged default is applied by the login manager's session selection for that user, and takes effect only on the next login. Until then, `status` reports the running session and the staged one separately.
- Cancelling a staged choice is always possible before logout.
- Session-specific theme choices are stored per session, so switching sessions does not corrupt the other sessions' appearance.
- The GNOME option uses an Ubuntu-style arrangement (left dock, top bar) defined by Aureon's own layout data. The XFCE option has a conventional panel arrangement.

### CLI flags (`aureon-session`)

- `list`: installed and available sessions, with the running one marked.
- `stage plasma|xfce|gnome`: set the default for the next login.
- `unstage`: remove the staged choice.
- `status [--json]`: running session, staged session, and the system default.
- `install xfce|gnome` and `remove xfce|gnome`: delegate to the software center's feature-set mechanism.
- `--system`: set the system-wide default (needs authorization).

### Config and state paths

- `/etc/aureon/session.conf`: the system default session (Plasma).
- `~/.config/aureon/session.conf`: the per-user staged session.
- `/usr/share/aureon/sessions/`: Aureon-authored session descriptions and per-session layout and theme data.

### D-Bus and systemd interactions

- Reads the running session type and identifier from logind. Stages the choice using the display manager's per-user session setting (through AccountsService where present).
- Logout and reboot actions are requested through the session manager and logind respectively, never forced.
- No live restart of the shell, compositor, or display server is ever issued by the Theme Manager for a session change.

### Failure states

- Requested session not installed: the stage is rejected with an offer to install it.
- Display manager lacks per-user session support: the system-wide staging is used and the message says so.
- Staged session removed before logout: the stage is cleared and the user is notified, and the login falls back to Plasma.
- Session fails to start at login: the display manager falls back to the system default, and the failure is journaled and surfaced in the welcome checklist.

### Acceptance tests (Debian 13)

- [ ] A fresh default install lists only Plasma as installed, with XFCE and GNOME as available.
- [ ] `aureon-session stage xfce` leaves the running Plasma session unchanged (same session identifier and same shell process before and after), and `status` shows running Plasma and staged XFCE.
- [ ] The Theme Manager UI shows the logout/reboot prompt after a session choice, and never shows a "switched" confirmation until a new login occurs.
- [ ] After logout and login, the staged session is running, and `status` shows no staged choice.
- [ ] `unstage` before logout restores Plasma for the next login.
- [ ] Removing the XFCE feature set while it is staged clears the stage and the next login is Plasma.
- [ ] Per-session theme choices survive switching Plasma to XFCE and back.
- [ ] `stage gnome` without the GNOME feature set installed is rejected with exit 1 and an install offer.
