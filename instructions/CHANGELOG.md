# Changelog — instructions and project

All notable changes to Aureon and to the agent workflow.

## 2026-11-28 — v1.2 development starts

### Added
- Shared instructions directory: README, DEEPSEEK, CLAUDE, ARCHITECTURE,
  DEVELOPMENT_RULES, AGENT_COORDINATION, CHANGELOG, TASKS.
- v1.2 milestone plan: Aurora visual identity, lightweight profiles, laptop
  support, graphical installer, hardware/tuning apps, software ecosystem,
  testing, publishing.

### Blocked
- Claude CLI is unauthenticated (`loggedIn: false`); Sonnet unavailable.
  No Opus/Haiku fallback used. Claude tasks blocked.

### Baseline
- v1.0.0 “Cascade” ISO built and validated, live desktop and installer tested
  in QEMU/KVM; see `docs/test-report.md`.

## 2026-11-28 — Claude review pass

### Fixed
- `aureon-helper profile-set`: correct installed check; only installs packages with an apt candidate.
- `tuning.apply`: unsupported governor/EPP/profile values are skipped and logged instead of half-applying; failures are returned.
- `backup.create`: tar argument order (`-C` before `--files-from`; previously tar exited non-zero), archive and list file excluded from their own contents, partial archives removed on failure.
- `cleaner`: user-cache no longer double counts or removes Aureon/own-target dirs; trash `info` cleared with `files`.
- `network`: nmcli escaped-colon parsing; Bluetooth radio via helper `bluetooth-power`; disconnect picks a connected device.
- `hardware.batteries`: charge- vs energy-based units normalised (Wh/W).
- Laptop Manager: probes off the GUI thread, debounced brightness/LED writes, selected LED honoured, no `N/A%`, async radio toggles, guarded Network Manager launcher.
- Hardware Center: launchers check the program exists; NVIDIA Settings only enabled with NVIDIA GPU.

### Added
- `software/tests/test_review.py`.
- `docs/claude-review.md`.

### Not tested
- No physical hardware (battery, backlight, LEDs, GPUs) was available; behaviour is verified with sysfs fixtures and offscreen Qt only. The ISO was not rebuilt after these edits.

## 2026-11-28 — final installer and release fixes

- Claude Sonnet 5.5 review integrated: backup tar argument order/self-exclusion,
  cleaner cache accounting, nmcli escaped-colon parsing, Bluetooth helper
  action, charge-based battery units, Laptop Manager worker thread/debounce,
  Hardware Center launcher checks, and five regression tests (35 total).
- Installer test found `useradd: user 'aureon' already exists`; the stock
  Calamares `removeuser` job now runs immediately before `users`.
- Final image includes the benchmark timer (`OnBootSec=55s`) and AppArmor on
  the live kernel command line.

## 2026-11-28 — v1.2.1 maintenance

- Claude Sonnet 5.5 created a new plain ASCII Fastfetch mark and config; DeepSeek
  verified it with Debian 13 Fastfetch.
- Added a second signed APT mirror (jsDelivr) and bumped `aureon-repo` to 1.2.1.
