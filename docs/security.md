# Security and privacy

Aureon's security model is deliberately conventional: Debian's security team,
signed repositories, AppArmor, a firewall, optional full-disk encryption, and
Flatpak sandboxing where it applies.

## Defaults

| Control | Default |
|---|---|
| AppArmor | Enabled (`apparmor=1 security=apparmor` on the kernel command line) |
| Firewall | UFW enabled, deny incoming, allow outgoing |
| Repository metadata | GnuPG-verified (Debian + Aureon archive) |
| Security updates | Automatic via unattended-upgrades |
| Disk encryption | Optional LUKS2 in the installer |
| Screen lock | Enabled after 5 minutes |
| Root account | Locked; administration through sudo/polkit |
| Live account | No password, passwordless sudo, deleted by the installer |
| Telemetry | None. Aureon ships no analytics or phone-home service |
| Crash reporting | None enabled by default |

## What ships and what does not

- **No hardcoded passwords, private keys, tokens, or credentials** are in the
  ISO or either repository.
- The **archive signing private key** exists only in the build environment. The
  ISO contains the public half.
- The live account cannot log in with a password (`passwd -l`); it exists to run
  the live desktop and installer. Calamares deletes it and removes
  `/etc/sudoers.d/99-aureon-live` from the installed system.
- Proprietary firmware and drivers are downloaded from Debian, not bundled
  beyond Debian's firmware packages.

## Authentication and privilege

Desktop applications do not call `sudo` with arbitrary arguments. They call
`/usr/libexec/aureon-helper`, which exposes a fixed action whitelist (APT, driver,
Flatpak, and a small set of services), validates every argument, and never uses a
shell. Polkit authenticates the request as an administrator.

## Disk encryption

Calamares supports LUKS2 full-disk encryption. The passphrase is chosen during
installation and is never stored by Aureon. Encryption protects data at rest; it
does not protect a running, unlocked session.

Hibernation with encrypted swap is not configured by default at 1.2.

## Firewall

```bash
sudo ufw status verbose
sudo ufw allow 22/tcp        # only if you need SSH
sudo ufw enable
```

The KDE Firewall module (`plasma-firewall`) provides a graphical view. UFW is
enabled on the installed system and on the live ISO.

## AppArmor

```bash
sudo aa-status
```

AppArmor profiles are enforced for services that ship them. Aureon does not
disable AppArmor to make applications work; if a profile blocks a legitimate
application, report it.

## Flatpak

Flatpak applications run in a sandbox. Review permissions:

```bash
flatpak info --show-permissions <app-id>
```

Flathub is never enabled silently. Install Flatseal if you want a graphical
permission editor.

## Privacy

Aureon does not include telemetry, usage analytics, advertising, or a
Canyon-Lake-Labs account. Applications you install (Steam, Discord, browsers,
etc.) have their own privacy policies. Firefox ESR ships with Debian's defaults;
review its settings.

## Secure Boot

The 1.2 ISO is not signed by Canyon Lake Labs. Secure Boot must be disabled to
boot the ISO, or the Debian shim can be enrolled for an installed system. The
NVIDIA proprietary module requires MOK enrollment or Secure Boot disabled. This
is documented rather than hidden; signing the ISO is on the roadmap.

## Reporting a vulnerability

Do **not** open a public issue. Use GitHub's private vulnerability reporting for
the affected repository:

- <https://github.com/Canyon-Lake-Labs/Aureon-Linux/security/advisories/new>
- <https://github.com/Canyon-Lake-Labs/software/security/advisories/new>

Include the affected version, a reproduction, and impact. Canyon Lake Labs will
acknowledge within 7 days and coordinate disclosure. Debian package
vulnerabilities should also be reported to the Debian Security Team.

## Hardening reference

`/etc/sysctl.d/90-aureon.conf` applies conservative kernel hardening
(`kptr_restrict`, `dmesg_restrict`, `ptrace_scope`, SYN cookies, rp_filter,
protected links). These settings avoid breaking Steam, Wine, and NVIDIA.
