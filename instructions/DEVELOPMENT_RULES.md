# Development rules

## General

- Work only in `/mnt/cll-storage/aureon` (or a documented worktree).
- Read `instructions/` before editing.
- Update `TASKS.md` before starting and after finishing.
- One logical change per commit.
- Do not overwrite unrelated work.
- No secrets, tokens, keys, or passwords in source, build logs, or ISOs.
- No destructive host changes, no host overclocking, no rebooting the host.

## Python / Qt

- Target Debian 13: Python 3.13, PySide6 6.8, python3-apt, psutil.
- Keep `python3-apt` work on the GUI thread.
- All privileged mutations go through `/usr/libexec/aureon-helper` with fixed,
  validated actions. Never add an arbitrary-command action.
- No fake buttons. Every control must call a real backend or be disabled with
  an explanation.
- Headless tests must run with `QT_QPA_PLATFORM=offscreen`.
- Preserve the `aureonlib.qt` visual language.

## Shell / build

- `bash`, `set -Eeuo pipefail`, quoted variables.
- Validate package names against trixie before adding them.
- Do not modify a running build script; stop/restart the build.
- Keep apt cache and build outputs out of git.
- Test ISO changes with `validate-iso.sh` and QEMU.

## Performance

- Measure with `scripts/benchmark.sh` in a defined VM profile.
- Report both target and actual; never fabricate.
- Optimizations must not disable AppArmor, UFW, updates, or encryption.

## Hardware

- Detect capability before exposing a control.
- Never write unsupported sysfs paths.
- Never auto-apply tuning at boot.
- Document what is tested in QEMU vs physical hardware.

## Licensing

Original work is under the Canyon Lake Labs License 2.0
(`LicenseRef-CLL-2.0`). Debian/KDE components retain upstream licenses. Do not
copy incompatible assets.
