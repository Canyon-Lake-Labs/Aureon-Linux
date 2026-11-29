# Aureon Linux 1.3.1-beta2 Delfino — desktop experiences

Delfino beta 2 turns Aureon's KDE Plasma desktop into a selectable set of complete
desktop experiences. A theme changes the panel layout, launcher, taskbar
behaviour, window decoration, colours, icons, cursor, sound theme, wallpaper
and animation policy — not only the wallpaper.

All artwork and sounds are original Aureon assets. Theme Manager previews are generated Aureon illustrations, not screenshots. The visual refresh has not yet been re-captured in QEMU, so every theme is recorded as `partial` verification rather than live-tested. The themes reproduce a
recognisable visual language using Plasma 6 and KWin mechanisms; they do not
contain Microsoft or Ubuntu binaries, wallpapers, sounds, fonts or trademarks.

## Included experiences

| Theme | Family | Default look | Resource level |
|---|---|---|---|
| Aureon Luna | Windows-inspired | XP-style Luna, blue/silver/olive | Low |
| Aureon Aero | Windows-inspired | Glassy rounded taskbar and Start orb | Medium |
| Aureon Metro | Windows-inspired | Flat dark taskbar and squared controls | Low |
| Aureon Fluent | Windows-inspired | Rounded, centred or left-aligned taskbar | Medium |
| Aureon Ubuntu | Ubuntu-inspired | Top bar, Activities-style launcher, dock | Medium |
| Aureon Unity | Ubuntu-inspired | Vertical launcher and global-menu bar | Medium |
| Aureon Classic | Ubuntu-inspired | Traditional top and bottom panels | Low |
| Aureon KDE | Native Plasma | **Default and flagship**: navy/teal, cyan accent, floating rounded panel, dark and light | Medium |

Aureon KDE is the default experience; the other seven are selectable in the Theme Manager. It is also the fallback if another experience misbehaves.

## Optional desktop sessions

KDE Plasma is the default. **Xfce 4** and an **Ubuntu-style GNOME** session are
available from Theme Manager → Desktop sessions. They are real Debian sessions
selected at the SDDM login screen, not Plasma layouts. See
[Desktop sessions](sessions.md).

## Theme Manager

`aureon-theme-manager` lists the installed experiences, shows their previews and
dependencies, applies a theme, restores the previous state, resets defaults,
and imports/exports user theme configurations. It stores the per-user choice
under `~/.config/aureon/` and uses supported Plasma/KWin tools rather than
editing files by hand.

The source catalog lives in `config/aureon/themes/` and is installed read-only
under `/usr/share/aureon/themes/`. Theme data is validated before application.

## Themes and hardware

Aero-style blur and translucency are optional. The XP, Metro and Classic
experiences are deliberately light on animation and effects; Aureon KDE uses modest blur and a floating panel. No theme disables
security services, changes update signatures, or requires a proprietary driver.

## What is verified

Verification status is recorded in `docs/test-report.md`. QEMU proves the
Plasma/QML plumbing and theme switching on the earlier pre-refresh capture; it does not prove physical Chromebook,
Wi-Fi, Bluetooth, or audio-codec behaviour.

## Recovery

If a theme leaves the desktop in a bad state:

1. Switch to a TTY (`Ctrl+Alt+F3`) and log in.
2. Run `aureon-theme-manager --reset` or choose **Aureon KDE** in the app.
3. If the session cannot start, remove the per-user theme marker with
   `rm ~/.config/aureon/theme.json` and log in again; Plasma will use its
   native defaults.
