# Mainstream distribution audit

Debian is the base OS of Aureon Linux. Upstream `.deb` packages are installed unmodified from Debian's archives. Nothing in this audit means a component from another distribution has been imported, vendored, or adapted. Aureon is CLL-2.0 source-available, and no GPL/AGPL/LGPL or CC-BY-SA code may enter CLL-licensed files.

Source of truth: the verified-facts file prepared for this audit. Licenses below are exactly as recorded there. Nothing was inferred.

## Action tags

- `[DIRECT_MIT_USE]`: permissively licensed and cleared for direct use, subject to attribution obligations. No repository in this pass qualifies. The tag name is a project convention; an actual direct-use item would be licensed under its stated permissive license, not necessarily MIT.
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
| MX Linux: https://github.com/MX-Linux/mx-installer | GUI installer | Apache-2.0 (`LICENSE`/`NOTICE`) but GPL-2+ in `debian/copyright`; mixed/conflicting | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/mx-tools | Configuration tools | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/build-iso-mx | ISO build system | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/plasma-look-and-feel-theme-mx | Plasma look-and-feel | GPL-3.0 | [CLEAN_ROOM_MIRROR] |
| MX Linux: https://github.com/MX-Linux/desktop-defaults-mx-kde | KDE desktop defaults | GPL-2+ | [CLEAN_ROOM_MIRROR] |
| Debian: https://salsa.debian.org/live-team/live-build | Live build | GPL-3+ | [CLEAN_ROOM_MIRROR] |
| Debian: https://salsa.debian.org/installer-team/debian-installer | Installer build system | GPL-2+ | [CLEAN_ROOM_MIRROR] |

Row count: 28 (0 `[DIRECT_MIT_USE]`, 28 `[CLEAN_ROOM_MIRROR]`). No component in this pass is cleared for direct use.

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

**No repository in this pass is cleared for direct use.** The apparent
Apache-2.0 candidate, MX-Linux/mx-installer, is not clean enough to import:

- Its top-level `LICENSE` and `NOTICE` say Apache-2.0.
- Its `debian/copyright` says GPL-2 or later.
- It also contains a `MEPIS_Collective_Work_License` file.
- The Apache-2.0 and GPL-2+ statements cannot both be assumed to cover the
  same files. Until the copyright holder clarifies the per-file licensing,
  Aureon treats the whole repository as clean-room only.

Therefore no exact files are selected for import. If a future written
clarification clears a specific commit, the import would need a per-file audit
of `LICENSE`, `NOTICE`, `debian/copyright`, `MEPIS_Collective_Work_License`,
and every source/header before any file is copied. The default remains: do not
import it.

No GPL, AGPL, LGPL, or CC-BY-SA code, themes, icons, configuration, or text may
enter CLL-licensed files. Debian packages are installed unmodified as the base
OS foundation, with versions recorded in the package manifest.

## What Aureon should adopt## What Aureon should adopt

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
