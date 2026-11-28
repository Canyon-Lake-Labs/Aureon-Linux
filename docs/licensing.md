# Licensing

Aureon Linux combines original Canyon Lake Labs work with unmodified Debian
packages and optional third-party software. This page explains what is under
which license. It is a summary, not legal advice.

## Original Aureon work

| Component | License |
|---|---|
| Build scripts, configuration, CLI, applications, library | MIT |
| Wallpapers, logo, icons, sounds, GRUB/Plymouth/SDDM/Calamares art | CC BY-SA 4.0 |
| Documentation | CC BY-SA 4.0 |
| “Aureon Linux”, “Aureon”, “Cascade”, the arch mark | Trademarks of Canyon Lake Labs |

The MIT and CC BY-SA texts are in `LICENSE`. Trademark use is governed by
`TRADEMARK.md`. You may redistribute unmodified official ISOs; modified builds
must not be presented as official releases.

## Debian

Aureon is based on Debian 13 (trixie). Debian packages retain their upstream
licenses. Most are in `main` and comply with the Debian Free Software Guidelines;
`contrib`, `non-free`, and `non-free-firmware` contain software under other
terms.

- Copyright files: `/usr/share/doc/<package>/copyright` on an installed system.
- Package sources: <https://deb.debian.org/debian/> and
  <https://sources.debian.org/>.
- Debian license information: <https://www.debian.org/legal/licenses/>.

Canyon Lake Labs does not relicense Debian packages. Where the GPL requires
source availability, the corresponding Debian source packages are available from
Debian mirrors and `sources.debian.org`; Aureon's own GPL-covered components (if
any are added later) will be published in the BaseOS repository.

## KDE

KDE Plasma, Frameworks, and Gear applications are distributed under LGPL-2.1+,
GPL-2.0+, and compatible licenses. Sources: <https://invent.kde.org/>. Aureon's
theme files that derive from Breeze (cursor and icon themes) retain the Breeze
licenses and attribution; see the copyright files installed by
`breeze-cursor-theme` and `kf6-breeze-icon-theme`.

## Firmware

`firmware-linux` and related packages contain proprietary firmware blobs
redistributed by Debian under the vendors' permission. They are installed by
default because without them many Wi-Fi, GPU, and audio devices do not work.
Their licenses are in `/usr/share/doc/firmware-*/copyright`. They are not
Canyon Lake Labs software.

## NVIDIA

The NVIDIA driver, CUDA toolkit, and userspace libraries are proprietary and
governed by NVIDIA's license. **Aureon does not ship them in the ISO.** The
Welcome Center, Gaming Center, and `aureon drivers` install them from Debian
`non-free` only after the user accepts the license. The open kernel modules are
open source, but the userspace driver remains proprietary.

## Steam

`steam-installer` is in Debian `non-free`. It installs Valve's launcher, which
downloads the Steam client from Valve at first run under the Steam Subscriber
Agreement. Aureon does not redistribute the Steam client or game content.

## Discord, Heroic, Bottles, and Flathub

These are installed from **Flathub** only if the user enables it. Each
application has its own license (Discord is proprietary; Heroic and Bottles are
open source). Flathub's terms and each app's license apply. Aureon does not
redistribute these applications in the ISO.

## Codecs

Aureon includes Debian's `gstreamer1.0-plugins-*` and `ffmpeg` packages. Patent
and license terms for codecs vary by jurisdiction. The optional
`libavcodec-extra` package adds encoders; installing it is the user's choice.

## Export control

Cryptography and some media/driver software may be subject to export control
laws. You are responsible for compliance in your jurisdiction.

## Reporting a licensing problem

If you believe Aureon distributes something it should not, contact
`legal@canyonlakelabs.com` with the package name and evidence. We will remove or
correct it promptly.
