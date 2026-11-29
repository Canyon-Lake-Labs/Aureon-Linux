# Licensing

Aureon Linux is **source-available**, not open source. The original work is
licensed under **The Canyon Lake Labs License, Version 2.0**
(`SPDX-License-Identifier: LicenseRef-CLL-2.0`). Read [LICENSE](../LICENSE) and
[NOTICE.md](../NOTICE.md) before using, copying, or distributing anything.

## What the CLL License allows

- Run and study the Work for personal, non-commercial use.
- Distribute an **exact, unmodified** copy for free, with the Complete Source,
  this license, and attribution.
- Make a Changed Version **only for your own private use**, on devices you own,
  and never share, publish, host, or describe it in enough detail to recreate.

## What it prohibits

- Commercial use of any kind, including evaluation for a business, school,
  government, or nonprofit.
- Distributing or hosting a modified version, fork, patch, Bundle, or public
  derivative.
- AI/ML use: training, fine-tuning, datasets, embeddings, indexing, evaluation,
  or code-assistant ingestion.
- Removing notices, relicensing, selling, sublicensing, or claiming the Work is
  open source.
- Providing the Work to sanctioned parties or using it in prohibited fields
  (weapons, surveillance, biometric identification, medical diagnosis, etc.).

The license terminates immediately on breach. Permission requests:
`legal@canyonlakelabs.com`.

## The Work

Original Canyon Lake Labs material covered by the CLL License:

| Component | Location |
|---|---|
| Build system, ISO pipeline, repository tooling | `build/`, `scripts/`, `packages/`, `repository/`, `iso/`, `kernel/` |
| Aureon system configuration and branding | `config/` |
| Documentation and website | `docs/`, `website/` |
| Aureon applications, CLI, helper, library | `software` repository |
| Logo, wallpapers, icons, sounds, installer art | `config/branding/`, `software/icons/` |

## Third-party components

Aureon is based on Debian 13 and includes software owned by others. Those
components are **not** part of the Work and are governed only by their own
licenses. The CLL License does not restrict your rights in them.

| Component | Typical license | Source |
|---|---|---|
| Debian packages | GPL, LGPL, MIT, BSD, others | https://sources.debian.org/ |
| Linux kernel | GPL-2.0 | https://kernel.org/ |
| KDE Plasma / Frameworks / Gear | LGPL-2.1+, GPL-2.0+ | https://invent.kde.org/ |
| Mesa (RADV, ANV, llvmpipe) | MIT, Apache-2.0 | https://mesa3d.org/ |
| PipeWire / WirePlumber | MIT / LGPL-2.1+ | https://pipewire.org/ |
| NetworkManager | GPL-2.0+ / LGPL-2.1+ | https://networkmanager.dev/ |
| Calamares | GPL-3.0+ | https://calamares.io/ |
| Flatpak | LGPL-2.1+ | https://flatpak.org/ |
| PySide6 / Qt | LGPL-3.0 / GPL-3.0 | https://code.qt.io/ |
| Xfce 4 packages | GPL/LGPL/BSD, installed from Debian | `/usr/share/doc/xfce4*/copyright` |
| GNOME Shell, Yaru, Ubuntu wallpapers | GPL/LGPL/CC-BY-SA, installed unmodified from Debian | `/usr/share/doc/<package>/copyright` |
| Firmware blobs | Vendor licenses, redistributed by Debian | `/usr/share/doc/firmware-*/copyright` |

Every installed package's copyright file is at
`/usr/share/doc/<package>/copyright`. Where a third-party license grants rights
that conflict with the CLL License, the third-party license controls for that
component (section 9 of the CLL License).

## Proprietary software that is not shipped

Aureon does **not** redistribute NVIDIA drivers, CUDA, Steam, Discord, Heroic,
Bottles, or other proprietary applications. They are installed by the user:

- **NVIDIA / CUDA** — Debian `non-free`, after accepting NVIDIA's license.
- **Steam** — Debian `non-free` `steam-installer`; the client is downloaded from
  Valve under the Steam Subscriber Agreement.
- **Discord, Heroic, Bottles** — Flathub, opt-in, under their own terms.
- **Xfce 4 and Ubuntu-style GNOME** — optional Debian sessions installed from
  Theme Manager on request. They are not part of the CLL-licensed artwork and
  retain their upstream licenses.

The ISO includes proprietary **firmware** because Debian redistributes it with
permission and many devices do not work without it. Those blobs are not Canyon
Lake Labs software.

## Codecs

Debian's GStreamer and FFmpeg packages are included under their upstream
licenses. Patent terms vary by jurisdiction. The optional `libavcodec-extra`
package is the user's choice.

## Contributing and feedback

The license does not accept contributions (section 11). Do not send patches,
pull requests, or confidential information. Bug reports, hardware reports, and
security reports are welcome under the feedback license in section 10.

## Export control

Cryptography and some media/driver software may be subject to export-control
laws. You are responsible for compliance in your jurisdiction.

## Reporting a licensing problem

Contact `legal@canyonlakelabs.com` with the package or file and evidence. We will
correct genuine mistakes promptly.
