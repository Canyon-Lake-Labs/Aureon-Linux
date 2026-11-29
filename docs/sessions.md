# Desktop sessions

Aureon Linux uses **KDE Plasma 6 as its default desktop**. Plasma is installed
in the base image, selected for live autologin, and remains the system default
on installed systems.

Two additional real desktop sessions are available on demand:

| Session | What it is | Status |
|---|---|---|
| **Xfce 4** | Xfce 4 with Thunar, the standard panel, settings daemons, and Xfce terminal | Optional; not in the base image |
| **Ubuntu-style GNOME** | GNOME Shell with Ubuntu's Yaru GTK, icon, Shell, and sound themes plus Ubuntu Dock | Optional; not in the base image |

These are not Plasma skins. They are separate sessions provided by Debian
packages. The Ubuntu-style session is built from GNOME and Yaru packages; it is
not Canonical Ubuntu and is not endorsed by Canonical.

## Install a session

Open **Theme Manager → Desktop sessions…** and choose **Install Xfce 4** or
**Install Ubuntu-style GNOME**. The fixed package sets are installed through
the Aureon privileged helper after APT is refreshed. The helper uses
`--no-install-recommends` so GNOME cannot pull in GDM and replace SDDM. Nothing
is removed, and Plasma stays selected as the default.

The CLI equivalent is:

```sh
aureon-session list
aureon-session install xfce
aureon-session install ubuntu
```

> The Theme Manager dialog is the supported graphical path in this build. The
> `aureon-session` command is provided by the same module for scripted use.

## Choose the session at login

Installing a session does **not** change the running desktop. Log out, then use
the session selector in the SDDM login screen and choose:

- **Plasma** — default
- **Xfce Session**
- **GNOME** / **GNOME on Xorg**

The login manager remembers the last choice for that account. To return to
Aureon's primary desktop, choose Plasma again.

## Branding defaults

The packages include small per-session defaults:

- `aureon-gnome-defaults` applies Yaru Dark, Yaru icons, the Aureon wallpaper,
  and enables Ubuntu Dock at the bottom of the screen. It runs only in GNOME.
- `aureon-xfce-defaults` applies Yaru Dark, Yaru icons, and Noto Sans 10. It
  runs only in Xfce.

These scripts do not modify Plasma settings. Plasma's own theme is managed by
the Theme Manager and the `Aureon KDE` default.

## Licensing and removal

The session packages are installed unmodified from the Debian archive. GNOME,
Xfce, Yaru, and Ubuntu wallpapers keep their own licenses; they are not
relicensed under CLL 2.0. See [Licensing](licensing.md).

To remove an optional session later:

```sh
sudo apt remove xfce4 xfce4-goodies xfce4-session xfce4-terminal xfce4-settings thunar
# or
sudo apt remove gnome-shell gnome-session gnome-terminal nautilus \
  gnome-control-center gnome-tweaks gnome-shell-ubuntu-extensions \
  yaru-theme-gtk yaru-theme-icon yaru-theme-gnome-shell yaru-theme-sound \
  ubuntu-wallpapers
```

Do not remove Plasma or SDDM. The Theme Manager's install path never does.

## Verification status

The session configuration and package names are validated against Debian 13
metadata in the source tree. A full QEMU login test of both sessions is still
required before this document can claim them as live-tested.
