# Reporting and contributing

Aureon Linux is **not open for external code contributions**. Section 11 of the
Canyon Lake Labs License 2.0 states that we do not accept contributions, and
section 8 prohibits public forks, patches, and derivatives. Do not send pull
requests, patches, or confidential information.

We do welcome:

- **Bug reports** with reproducible steps.
- **Hardware reports** with `aureon doctor`, `aureon hardware`, and `lspci -nnk`.
- **Security reports** sent privately per [SECURITY.md](SECURITY.md).
- **Documentation corrections** as issue reports (not patches).
- **Licensing questions** to `legal@canyonlakelabs.com`.

## Before you report

- Read [docs/index.md](docs/index.md), especially troubleshooting and FAQ.
- Search existing issues.
- Remove passwords, tokens, serial numbers, and personal data.
- Never include a private key or a full `~/.config` archive.

## What makes a good report

1. Aureon version (`cat /etc/os-release`).
2. Physical or virtual machine, CPU/GPU, UEFI or BIOS.
3. Exact steps, expected behaviour, actual behaviour.
4. `aureon doctor` output and relevant `journalctl -b -p warning` lines.
5. Whether the issue also occurs on a stock Debian 13 live image.

Maintainers may close reports that cannot be reproduced, that concern
unsupported hardware, or that ask us to violate the license.

## Feedback license

By sending a report or suggestion, you grant Canyon Lake Labs the perpetual,
irrevocable, worldwide, royalty-free license described in section 10 of the CLL
License to use it for any purpose, with no credit or payment. Do not send
anything you need to keep confidential.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
