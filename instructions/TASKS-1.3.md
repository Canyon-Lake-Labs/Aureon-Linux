# Aureon Linux 1.3 — Delfino task board

Branch (both repositories): `aureon-linux-1.3-delfino`

Status: `TODO` · `IN PROGRESS` · `REVIEW` · `BLOCKED` · `DONE`

## Ownership

| Area | Owner |
|---|---|
| Theme catalog, Theme Manager, Plasma layouts, theme tests | Claude |
| Boot/GRUB/Plymouth, SDDM account selection, packages, Build integration, docs, integration tests | DeepSeek |
| System applications (existing suite + Accounts entry) | Shared |

## Phase 0 — baseline

| # | Task | Owner | Status |
|---|---|---|---|
| 0.1 | Audit both repositories and v1.2 build system | DeepSeek | DONE |
| 0.2 | Create `aureon-linux-1.3-delfino` in both repos | DeepSeek | DONE |
| 0.3 | Verify Claude CLI authentication/model | DeepSeek | DONE |
| 0.4 | Define 1.3 theme/experience contract | Claude | IN PROGRESS |
| 0.5 | Record baseline limitations | DeepSeek | DONE |

## Phase 1 — theme architecture

| # | Task | Owner | Status |
|---|---|---|---|
| 1.1 | 8-theme catalog and generated assets | Claude | IN PROGRESS |
| 1.2 | Apply/restore/import/export backend | Claude | IN PROGRESS |
| 1.3 | Theme Manager GUI and package | Claude | IN PROGRESS |
| 1.4 | Theme unit/offscreen tests | Claude | IN PROGRESS |
| 1.5 | Build-time theme installation | DeepSeek | TODO |
| 1.6 | First-login default Aureon Aero application | DeepSeek | TODO |

## Phase 2 — boot, login, accounts

| # | Task | Owner | Status |
|---|---|---|---|
| 2.1 | Delfino version metadata and wallpaper | DeepSeek | DONE |
| 2.2 | GRUB theme, countdown, recovery/firmware/safe entries | DeepSeek | DONE |
| 2.3 | Plymouth Delfino animation and status text | DeepSeek | DONE |
| 2.4 | SDDM account selector, Other User, show password, session selector | DeepSeek | DONE |
| 2.5 | KDE user manager package and Control Center entry | DeepSeek | DONE |
| 2.6 | Autologin remains explicit/off by default | DeepSeek | DONE |
| 2.7 | QEMU SDDM account-selection test | DeepSeek | TODO |

## Phase 3 — hardware and services

| # | Task | Owner | Status |
|---|---|---|---|
| 3.1 | Add `wpasupplicant`, `iw`, `wireless-regdb` to build | DeepSeek | DONE |
| 3.2 | Add `firmware-sof-signed`, PipeWire audio and Bluetooth SPA packages | DeepSeek | DONE |
| 3.3 | Add GLK `community/sof-glk.ri` compatibility link | DeepSeek | DONE |
| 3.4 | `aureon audio status/diagnose` | DeepSeek | DONE |
| 3.5 | `aureon network status/diagnose` | DeepSeek | DONE |
| 3.6 | Physical Chromebook Wi-Fi/audio validation | DeepSeek | BLOCKED (no hardware) |

## Phase 4 — desktop applications

| # | Task | Owner | Status |
|---|---|---|---|
| 4.1 | Preserve existing real applications and package them | DeepSeek | DONE |
| 4.2 | Accounts entry (`user-manager`) in Control Center | DeepSeek | DONE |
| 4.3 | File manager / settings theme integration | Claude | IN PROGRESS |
| 4.4 | Remaining app-by-app redesigns | Shared | TODO |

## Phase 5 — build and validation

| # | Task | Owner | Status |
|---|---|---|---|
| 5.1 | Package manifest validation | DeepSeek | TODO |
| 5.2 | Build 1.3.0 ISO | DeepSeek | TODO |
| 5.3 | ISO structure validation | DeepSeek | TODO |
| 5.4 | QEMU live desktop and theme switching | DeepSeek | TODO |
| 5.5 | QEMU installer regression | DeepSeek | TODO |
| 5.6 | Document tested vs untested | DeepSeek | TODO |

## Known limits

- No physical Chromebook, Wi-Fi, Bluetooth, audio codec, NVIDIA or AMD test
  hardware is attached to this environment.
- Windows/Ubuntu-inspired themes use original Aureon assets and Plasma
  mechanisms; they are not copies of proprietary operating-system resources.
- Features that cannot be verified are reported as unverified, not complete.
