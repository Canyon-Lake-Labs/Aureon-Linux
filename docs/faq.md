# Frequently asked questions

**Is Aureon just Debian with a wallpaper?**
No. Aureon is Debian-based, but it has its own installer configuration, live
system, kernel/firmware package set, KDE defaults, signed package archive, six
original applications, gaming integration, security defaults, branding, and
release process. It does not fork Debian libraries, which is a deliberate
maintenance decision.

**Is Aureon affiliated with Debian, KDE, Valve, Bazzite, or Nobara?**
No. It is independently published by Canyon Lake Labs and is not endorsed by
those projects.

**Why Debian stable instead of Arch/Fedora?**
Security support, predictable upgrades, broad hardware enablement, and a large
package archive. Gaming performance comes from the kernel, Mesa, Proton, and
per-application settings rather than a rolling base.

**Does it run Steam and Windows games?**
Yes, through Steam/Proton, Lutris, and Wine. Anti-cheat support is outside our
control; some titles will not run.

**Is NVIDIA supported?**
Yes, via Debian `non-free`. Install it from the Welcome Center or
`aureon drivers nvidia`; accept NVIDIA's license and reboot. Secure Boot needs
MOK enrollment or must be disabled. See [nvidia.md](nvidia.md).

**Why isn't the NVIDIA driver in the ISO?**
It is proprietary, large, and hardware-specific. Shipping it would force every
user to accept a license they may not want, and it complicates Secure Boot.
Opt-in installation is the honest default.

**Where is Discord / Heroic / Bottles?**
They are not in Debian. Install them from Flathub after enabling it in the
Software Center. Aureon never enables Flathub silently.

**Is there telemetry?**
No. Aureon ships no analytics, accounts, or phone-home services.

**Can I use apt as normal?**
Yes. The Aureon archive is additive. Debian packages and repositories work
unchanged.

**How do I update?**
Security updates are automatic. Use the Update Manager or
`sudo aureon update --install` for everything. See [updates.md](updates.md).

**Does Aureon support Secure Boot?**
Not on the 1.0 ISO. The installed system can use Debian's shim, and NVIDIA
modules require MOK enrollment. Signed ISO artifacts are planned.

**Is Btrfs required?**
No. ext4 is the default; Btrfs is offered with Snapper. XFS is also available.

**Can I install on a laptop with hybrid graphics?**
Yes, but PRIME offload is documented rather than hardware-tested at 1.0. See
[nvidia.md](nvidia.md#prime-and-hybrid-laptops).

**How much RAM do I need?**
2 GiB with the low-resource profile; 8 GiB recommended. The live ISO is
comfortable with 4 GiB.

**Does Aureon collect crash reports?**
No. Use GitHub issues and include `aureon doctor` output manually.

**Can I rebrand or redistribute it?**
The original work is source-available under the Canyon Lake Labs License 2.0, not open source. You may redistribute an exact, unmodified copy for free with the Complete Source and attribution; commercial use, AI use, public forks, and modified distributions are prohibited. The Aureon name and logo are trademarks. See `LICENSE`, `NOTICE.md`, and `TRADEMARK.md`.

**Where is the source?**
<https://github.com/Canyon-Lake-Labs/Aureon-Linux> and
<https://github.com/Canyon-Lake-Labs/software>. Debian sources are at
<https://sources.debian.org/>.

**How do I report a security issue?**
Privately via GitHub Security Advisories; see [security.md](security.md).
