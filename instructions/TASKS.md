# Aureon v1.2 task board

Status: `TODO` · `IN PROGRESS` · `REVIEW` · `BLOCKED` · `DONE`

## Milestone 0 — setup

| # | Task | Owner | Status |
|---|---|---|---|
| 0.1 | Inspect repos, build env, Claude CLI | DeepSeek | DONE |
| 0.2 | Verify Sonnet availability | DeepSeek | BLOCKED (CLI logged out) |
| 0.3 | Create instruction set and plan | DeepSeek | DONE |
| 0.4 | Bump version 1.2.0 / Aurora | DeepSeek | TODO |

## Milestone 1 — identity

| # | Task | Owner | Status |
|---|---|---|---|
| 1.1 | New logo/icon/wordmark | Claude → DeepSeek interim | TODO |
| 1.2 | New wallpaper family + light/dark | Claude → DeepSeek interim | TODO |
| 1.3 | GRUB, Plymouth, SDDM, installer art | Claude → DeepSeek interim | TODO |
| 1.4 | New sounds, app icons, system icons | Claude → DeepSeek interim | TODO |
| 1.5 | Integrate identity into ISO/apps | DeepSeek | TODO |

## Milestone 2 — lightweight + profiles

| # | Task | Owner | Status |
|---|---|---|---|
| 2.1 | KDE/service/animation/logging optimization | DeepSeek | TODO |
| 2.2 | Minimal/Standard/Gaming profile metapackages | DeepSeek | TODO |
| 2.3 | Installer profile selection + post-install apply | DeepSeek | TODO |
| 2.4 | Profile switcher in Control Center | DeepSeek | TODO |
| 2.5 | Benchmark script + real measurements | DeepSeek | TODO |

## Milestone 3 — laptop + hardware

| # | Task | Owner | Status |
|---|---|---|---|
| 3.1 | Laptop Manager (battery, brightness, kbd light, Wi-Fi/BT) | Claude → DeepSeek interim | TODO |
| 3.2 | Hardware Center (CPU/GPU/storage/RAM/SMART) | Claude → DeepSeek interim | TODO |
| 3.3 | Performance Tuner (capability-gated) | Claude → DeepSeek interim | TODO |
| 3.4 | Power profiles + daemon conflict policy | DeepSeek | TODO |
| 3.5 | Laptop defaults, firmware, hybrid graphics docs | DeepSeek | TODO |

## Milestone 4 — installer

| # | Task | Owner | Status |
|---|---|---|---|
| 4.1 | Calamares branding/QSS/profile page | Claude → DeepSeek interim | TODO |
| 4.2 | Hardware detection/driver selection step | DeepSeek | DONE (driver selection; hardware summary) |
| 4.3 | Cleanup, GRUB restore, live-user removal | DeepSeek | TODO |
| 4.4 | Full install test on virtual disk | DeepSeek | DONE (Calamares all-done, branded SDDM) |

## Milestone 5 — applications

| # | Task | Owner | Status |
|---|---|---|---|
| 5.1 | Control Center | DeepSeek | TODO |
| 5.2 | Network Manager | DeepSeek | TODO |
| 5.3 | Backup | DeepSeek | TODO |
| 5.4 | Recovery | DeepSeek | TODO |
| 5.5 | Update Center (rename/expand) | DeepSeek | TODO |
| 5.6 | System Cleaner | DeepSeek | TODO |
| 5.7 | Terminal profile/launcher | DeepSeek | TODO |
| 5.8 | Software Center source labels/categories | DeepSeek | TODO |
| 5.9 | Gaming Mode session/launcher | DeepSeek | TODO |

## Milestone 6 — build, test, publish

| # | Task | Owner | Status |
|---|---|---|---|
| 6.1 | ISO build v1.2 | DeepSeek | DONE |
| 6.2 | Validation + QEMU boot | DeepSeek | DONE |
| 6.3 | Install test | DeepSeek | DONE |
| 6.4 | Performance measurements | DeepSeek | DONE |
| 6.5 | Push repos, release, report | DeepSeek | DONE |

## Claude blocked queue (requires Sonnet login)

- C1 artwork suite
- C2 new app UI implementation/review
- C3 installer visual polish
- C4 code review of v1.2 diffs

## Claude review pass (2026-11-28, Sonnet 5.5)

Review of DeepSeek's v1.2 baseline. Status `REVIEW` = changed by Claude, awaiting DeepSeek integration/verification. Details in `docs/claude-review.md`.

| # | Task | Owner | Status |
|---|------|-------|--------|
| R.1 | Laptop Manager: async probes, debounced sliders, battery units, honest controls | Claude | REVIEW |
| R.2 | Hardware Center: guarded launchers, NVIDIA Settings gated on hardware | Claude | REVIEW |
| R.3 | helper `profile-set`, tuning, backup, cleaner, network, hardware lib fixes | Claude (DeepSeek-owned files) | DONE / reviewed |
| R.4 | Calamares settings/modules/branding review (no packagechooserq) | Claude | DONE (no change needed) |
| R.5 | Regression tests `tests/test_review.py` (35 tests pass in builder container) | Claude | DONE |
| R.6 | Review of control-center, network-manager, backup, recovery, system-cleaner, terminal, performance-tuner UIs | Claude | NOT DONE (see risks) |
| R.7 | Visual asset review/regeneration | Claude | NOT DONE (no change made) |


## Final result

Aureon 1.2.0 build `adebd819…` passed ISO validation, booted the live desktop, ran the automated benchmark, completed a Standard-profile QEMU/KVM install, and reached the branded Aureon SDDM greeter. Physical hardware remains untested.
