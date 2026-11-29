# Bazzite inspiration notes

Bazzite is a Fedora-based gaming distribution by the Universal Blue project.
Its repository declares **Apache-2.0**. This note records design inspiration
only; no Bazzite code, artwork, text, or branding was copied into Aureon.

Source reviewed: <https://github.com/ublue-os/bazzite> (sparse checkout of the
README, `docs/`, and `system_files/`), plus the project's published desktop
screenshots used as visual references.

## What Bazzite does well

- **Gaming is the first screen, not a hidden package list.** The initial
  experience makes the install/launch decision obvious and keeps the desktop
  usable for normal work.
- **Strong hierarchy.** Large status/action areas, restrained accent colour,
  and a small number of primary buttons. The UI does not pretend a component
  is installed before it is.
- **Separation of concerns.** The image, hardware setup, gaming session, and
  ordinary desktop are distinct layers. A gaming mode is not a fake theme.
- **Named, reversible actions.** Quick-action style commands make maintenance
  discoverable without exposing a raw package manager.
- **Multiple desktop options are normal.** The project treats desktop choice
  as a first-class session decision rather than reskinning one shell into
  another.

## What Aureon adopts

| Bazzite idea | Aureon implementation |
|---|---|
| Gaming-first, honest status | Gaming Hub hero with Steam/Proton/overlay/GPU cards populated only from probes |
| Clear primary action | "Install Steam" or "Launch Gaming Mode" switches on real install state |
| No fake installed state | Shared `apt_candidate()` parser and installed-package checks |
| Quick, named maintenance | Fixed-helper actions for Steam, sessions, drivers, Wi-Fi repair |
| Desktop choice is a session | KDE default; Xfce 4 and Ubuntu-style GNOME installed on demand and selected at SDDM |
| Reversible state | Theme snapshots, restore previous, session staged for next login |

## What Aureon does not adopt

- Bazzite branding, logos, artwork, screenshots, or copy.
- Bazzite's image-based atomic update model. Aureon remains Debian/APT-based.
- Bazzite's game-specific presets, kernels, or packaging.
- Any code from the Bazzite repository. The Apache-2.0 license would allow
  direct use, but nothing was imported in this pass; the UI was reimplemented
  from the behavior notes above.

## Status

The Gaming Hub and Theme Manager changes are code-complete and covered by
focused tests. A fresh QEMU session capture and a real session-switch test are
still required before calling the redesigned UI live-tested.
