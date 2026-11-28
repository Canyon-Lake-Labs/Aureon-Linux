# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 1.0.x (Cascade) | Yes |
| Development / testing builds | Best effort, not for production |

## Reporting a vulnerability

**Do not open a public issue.** Use GitHub's private vulnerability reporting:

- Aureon Linux: <https://github.com/Canyon-Lake-Labs/Aureon-Linux/security/advisories/new>
- Software: <https://github.com/Canyon-Lake-Labs/software/security/advisories/new>

Or email `security@canyonlakelabs.com` with the subject `Aureon security`.

Include:

- Affected component and version.
- Reproduction steps or proof of concept.
- Impact (privilege escalation, data exposure, denial of service, etc.).
- Whether the issue also affects upstream Debian, KDE, or a third-party package.

## What to expect

- Acknowledgement within 7 days.
- An initial assessment within 14 days.
- Coordinated disclosure; we will credit you unless you prefer otherwise.
- Fixes for Aureon code are released as patch versions. Debian package issues are
  coordinated with the Debian Security Team.

## Scope

In scope:

- The Aureon privileged helper and polkit policy.
- Aureon applications and CLI.
- ISO build scripts, repository metadata generation, and signing.
- Default configuration that weakens security (firewall, AppArmor, sudo,
  autologin, update policy).
- Secrets accidentally committed to either repository.

Out of scope:

- Vulnerabilities in unmodified Debian packages (report upstream; we will help
  coordinate).
- Vulnerabilities in proprietary NVIDIA drivers, Steam, Discord, or Flatpak apps.
- Issues requiring physical access to an unlocked machine.
- Social engineering.

## Hardening notes

- The live account is locked and has passwordless sudo only on the live ISO; the
  installer removes it.
- The archive signing private key is never committed or shipped.
- Repository metadata is verified by APT. Do not disable signature checks.
- The helper validates package names, Flatpak IDs, and service units and never
  invokes a shell.
