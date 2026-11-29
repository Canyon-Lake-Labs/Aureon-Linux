# Mainstream distribution audit

Debian is the base OS of Aureon Linux. Upstream `.deb` packages are installed unmodified from Debian's archives. Nothing in this audit means a component from another distribution has been imported, vendored, or adapted. Aureon is CLL-2.0 source-available, and no GPL/AGPL/LGPL or CC-BY-SA code may enter CLL-licensed files.

Source of truth: the verified-facts file prepared for this audit. Licenses below are exactly as recorded there. Nothing was inferred.

## Action tags

- `[DIRECT_MIT_USE]`: permissively licensed (Apache-2.0 only in this set). Direct use is allowed, subject to the obligations below. The tag name is a project convention. The actual license is Apache-2.0, not MIT.
- `[CLEAN_ROOM_MIRROR]`: copyleft (GPL, AGPL, LGPL, CC-BY-SA). Do not copy code, themes, icons, configs, or text. Aureon re-implements the observed behavior from original specifications (see `clean-room-specs.md`).

## Verified repositories

| Distro & Repo URL | Feature / Component | Verified License | Action |
|---|---|---|---|
| Ubuntu: https://github.com/canonical/subiquity | Installer backend/UI | AGPL-3.0-or-later (`subiquity/`), GPL-3.0-only (all other content) | [CLEAN_ROOM_MIRROR] |
| Ubuntu: https://github.com/canonical/ubuntu-image | Official image builder | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Ubuntu: https://github.com/ubuntu/yaru | Yaru GNOME themes | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/mintinstall | Software Manager | GPL-2+ | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/mintupdate | Update Manager | GPL-3+ | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/mint-themes | Mint-X/Mint-Y themes | GPL-3+ | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/live-installer | Live installer | GPL-2+ | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/mint-live-session | Live session | GPL-3+ | [CLEAN_ROOM_MIRROR] |
| Linux Mint: https://github.com/linuxmint/mintdesktop | MATE/Xfce desktop config tool | GPL-2+ | [CLEAN_ROOM_MIRROR] |
| Pop!_OS: https://github.com/pop-os/iso | ISO production | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Pop!_OS: https://github.com/pop-os/shell | Tiling shell | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Pop!_OS: https://github.com/pop-os/system76-power | Power profiles | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Pop!_OS: https://github.com/pop-os/installer | Installer front-end/backend | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| elementary OS: https://github.com/elementary/os | OS build system | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| elementary OS: https://github.com/elementary/installer | Installer front-end | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| elementary OS: https://github.com/elementary/icons | Icon theme | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| Zorin OS: https://github.com/ZorinOS/zorin-desktop-themes | Desktop themes | GPL-2.0 | [CLEAN_ROOM_MIRROR] |
| Zorin OS: https://github.com/ZorinOS/zorin-icon-themes | Icon themes | CC-BY-SA-4.0 (share-alike copyleft, not permissive) | [CLEAN_ROOM_MIRROR] |
| Kali Linux: https://gitlab.com/kalilinux/packages/kali-themes | Theme package | GPL-3.0+ | [CLEAN_ROOM_MIRROR] |
| Kali Linux: https://gitlab.com/kalilinux/packages/kali-meta | Metapackage structure | GPL-3.0+ | [CLEAN_ROOM_MIRROR] |
| Kali Linux: https://gitlab.com/kalilinux/build-scripts/kali-installer | Installer build scripts | GPL-2.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/mx-installer | GUI installer | Apache-2.0 | [DIRECT_MIT_USE] |
| MX Linux: https://github.com/MX-Linux/mx-tools | Configuration tools | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/build-iso-mx | ISO build system | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/plasma-look-and-feel-theme-mx | Plasma look-and-feel | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/desktop-defaults-mx-kde | KDE desktop defaults | GPL-2+ | [CLEAN_ROOM_MIRROR] |
| Debian: https://salsa.debian.org/live-team/live-build | Live build | GPL-3+ | [CLEAN_ROOM_MIRROR] |
| Debian: https://salsa.debian.org/installer-team/debian-installer | Installer build system | GPL-2+ | [CLEAN_ROOM_MIRROR] |

Row count: 28 (1 `[DIRECT_MIT_USE]`, 27 `[CLEAN_ROOM_MIRROR]`).

Debian's Salsa instance is the authoritative source. GitHub mirrors of Debian projects are not.

## Excluded pending verification

These have no usable license metadata (NOASSERTION or no SPDX data) or were not license-confirmed. They are not in the action table, and Aureon takes no action on them, not even clean-room mirroring, until a license is confirmed from the repository itself.

| Repo | Reason |
|---|---|
| https://github.com/canonical/imagecraft | NOASSERTION in GitHub metadata |
| https://github.com/linuxmint/mintwelcome | No SPDX metadata |
| https://github.com/pop-os/cosmic-epoch | No SPDX metadata |
| https://github.com/MX-Linux/mx-welcome | No SPDX metadata |
| debian-cd | Not license-confirmed in this pass |
| desktop-base | Not license-confirmed in this pass |

The welcome/first-run area (spec G) is written purely from observable behavior of released products. It does not rely on the excluded repositories' sources. Component names that appear in the specs but not in the facts (for example system76-scheduler and Pop's system updater) are behavior references only. No license was verified for them, and no code or text was consulted or may be taken from them.

## Direct-use obligations

The only direct-use repository is MX-Linux/mx-installer (Apache-2.0). If Aureon incorporates any of it:

1. **License text.** Ship a copy of the Apache-2.0 license with the incorporated files.
2. **NOTICE.** If the upstream repository contains a NOTICE file, carry its attribution content forward in Aureon's own NOTICE file, in whatever location Aureon's distribution uses for third-party notices. Retain all copyright, patent, trademark, and attribution notices in the source files.
3. **Modified-file notices.** Every file Aureon changes must carry a prominent notice stating that it was changed, by whom, and when.
4. **Separation from CLL-2.0.** Incorporated Apache-2.0 files keep their own license header and are not relicensed to CLL-2.0. Aureon-authored additions may be CLL-2.0, and the boundary must be clear per file.
5. **Exact integration files.** None has been selected. Before any import, record the upstream commit, the file list, and the per-file license headers in a tracking note. This audit does not claim anything has been imported.
6. **No GPL contamination.** mx-installer must be checked for vendored or linked GPL code, including bundled helper scripts, translations, and assets. Anything under a different license is excluded from the import and mirrored clean-room instead. No GPL code may be copied from any other MX Linux, Ubuntu, Mint, Pop!_OS, elementary, Zorin, Kali, or Debian repo into the same files. This includes mx-tools and build-iso-mx, which share the MX organization but are GPL-3.0.
7. **Trademarks.** Apache-2.0 grants no trademark rights. Remove or replace MX Linux names and branding.

## What Aureon should adopt

Each item is a behavior idea only. Aureon implements it from its own specification, not from the cited project's implementation.

1. **Guided, resumable installer with a final review screen** (Ubuntu subiquity). The installer presents a summary of disk, user, and network choices before anything is written, and can resume after a failed step.
2. **Update manager with per-update safety context** (Linux Mint mintupdate). Updates are listed with a risk or category hint, and the user can defer individual packages. Kernel updates are handled in a separate lane.
3. **Software center that sorts by category and shows package origin** (Linux Mint mintinstall). Entries show whether a package comes from Debian, an Aureon repo, or Flatpak.
4. **Power profile selector with a clear "current profile" indicator** (Pop!_OS system76-power). Battery, balanced, and performance modes are offered. The change is applied through a system service, and the indicator reflects actual state.
5. **Reproducible, scripted ISO builds with a manifest** (Debian live-build; Pop!_OS iso; elementary os). Each ISO ships with a package manifest and checksum, and builds are repeatable from a clean checkout.
6. **Staged theme and layout switching** (Zorin desktop themes; Linux Mint mintdesktop). Appearance changes are previewed and recorded, and anything requiring a new session is clearly staged, not faked.
7. **Safe-by-default desktop defaults for KDE Plasma** (MX Linux desktop-defaults-mx-kde and Plasma look-and-feel). Panel layout, single-versus-double click, and compositing defaults are chosen for low-surprise behavior on modest hardware.
8. **Metapackage-based feature sets** (Kali kali-meta). Optional feature groups, such as gaming or developer tools, are installed and removed as a single named unit with clear dependency lists.
9. **Light-touch utility hub** (MX Linux mx-tools). Common maintenance tasks, including boot repair, driver install, and snapshot, are reachable from one place with plain-language descriptions.
10. **Consistent dark/light pairing with accent choices** (Ubuntu Yaru). Light and dark variants stay coherent, and the user picks an accent color without breaking contrast rules.
