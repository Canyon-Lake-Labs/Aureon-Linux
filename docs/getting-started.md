# Getting started

## The desktop

Aureon uses KDE Plasma 6 on Wayland by default, with an X11 session available
from the login screen (choose “Plasma (X11)”). The bottom panel contains the
application launcher, icon tasks, system tray, clock, and show-desktop button.
The default theme is **Aureon Dark** with an aurora-cyan accent. **Aureon Light**
is one click away in the Welcome Center or System Settings.

Every application has a keyboard-friendly interface. `Meta` opens the launcher;
`Meta+E` opens Dolphin; `Ctrl+Alt+T` opens Konsole.

## The Aureon applications

| App | Open it from | Use it for |
|---|---|---|
| Control Center | Launcher → Control Center | Profiles, security/power status, every tool |
| Laptop Manager | Launcher → Laptop Manager | Battery, brightness, radios, power, thermals |
| Hardware Center | Launcher → Hardware Center | CPU, GPU, storage, SMART, memory, sensors |
| Performance Tuner | Launcher → Performance Tuner | Capability-gated CPU/power tuning |
| Network Manager | Launcher → Network Manager | Wi-Fi, DNS, interfaces, connectivity |
| Backup / Recovery | Launcher → Backup / Recovery | `.tar.zst` archives; diagnostics and repairs |
| Software Center | Launcher → Software | Install/remove APT and Flatpak apps |
| Update Center | Launcher → Updates | Security and package updates, history |
| Gaming Center | Launcher → Gaming | Steam, Proton, profiles, Vulkan, drivers |

The same functionality is available in a terminal:

```bash
aureon system
aureon hardware
aureon update --check
aureon doctor
```

## Updates

Aureon applies **security** updates automatically every day through
`unattended-upgrades`. Feature updates and driver changes are never forced.
Open the Update Center to review and install everything, or run:

```bash
aureon update --check
sudo aureon update --install
```

A reboot is recommended after a kernel or graphics-driver update.

## Software

The Software Center reads the real Debian package index and the signed Aureon
archive. Search by name or description, inspect version, size, section, source,
and license, then install or remove. Flatpak is optional and **Flathub is never
enabled silently**; enable it from the Software Center or Welcome Center.

Useful terminal equivalents:

```bash
apt search <term>
apt show <package>
sudo apt install <package>
flatpak install flathub <app-id>
```

## Drivers

Open **Welcome Center → Drivers** or run `aureon drivers`. AMD and Intel use the
open-source kernel drivers and Mesa; no proprietary driver is needed. NVIDIA
users can install the proprietary driver after accepting NVIDIA's license. See
[nvidia.md](nvidia.md).

## Appearance

**Welcome Center → Appearance** applies:

- Aureon Dark / Aureon Light color schemes.
- Six wallpapers (Delfino, Aurora, Aurora Light, Nebula, Quantum, Minimal).
- Seven accent colors plus the eight Delfino desktop experiences.

The same controls exist in System Settings → Colors & Themes. Changes apply to
running applications immediately where the toolkit allows.

## Files, terminals, and browsers

Dolphin, Konsole, Ark, Gwenview, Spectacle, Kate, and Firefox ESR are installed.
The default shell is Bash. The default terminal profile is **Aureon**, using the
Aureon Dark palette and Noto Sans Mono.

## Storage and snapshots

`gparted` and KDE Partition Manager are installed. If you chose Btrfs, Snapper is
available:

```bash
sudo snapper -c root list
sudo snapper -c root create --description "before upgrade"
```

See [troubleshooting.md](troubleshooting.md#btrfs-rollback) before rolling back.

## Getting help

- `aureon doctor` prints actionable checks.
- Documentation: <https://github.com/Canyon-Lake-Labs/Aureon-Linux/tree/main/docs>
- Issues: <https://github.com/Canyon-Lake-Labs/Aureon-Linux/issues>
- Security reports: see [security.md](security.md).
