# Contributing to Aureon Linux

Thank you for helping. Aureon is a small, independent distribution; clear reports
and focused patches are more valuable than volume.

## Before you start

- Read [docs/architecture.md](docs/architecture.md) and
  [docs/building.md](docs/building.md).
- Search existing issues and pull requests.
- For security issues, **do not open a public issue** — see [SECURITY.md](SECURITY.md).
- For large features, open a proposal first so we can agree on scope.

## Ways to contribute

- **Hardware reports** — the most valuable contribution at 1.0. Include
  `aureon doctor`, `aureon hardware`, `lspci -nnk`, and whether the system is
  physical or virtual.
- **Bug reports** — include the Aureon version, the exact steps, expected vs
  actual behaviour, and relevant logs. Redact personal data.
- **Packaging fixes** — keep Debian compatibility; do not fork Debian libraries.
- **Documentation** — corrections and clarifications are welcome.
- **Translations** — the applications are English-first at 1.0; translation
  infrastructure is planned.

## Development setup

```bash
git clone https://github.com/Canyon-Lake-Labs/BaseOS.git
git clone https://github.com/Canyon-Lake-Labs/software.git
cd BaseOS
./build/build-iso.sh          # full ISO (Docker, ~25 GB free)
```

For software-only work:

```bash
cd software
python3 -m pytest -q
./packages/build-debs.sh out/
```

## Coding standards

- Shell: `bash`, `set -Eeuo pipefail`, quote variables, no unquoted globs.
- Python: 3.11+, type hints where practical, no new heavy dependencies without
  discussion. GUI code uses PySide6.
- Configuration: keep comments explaining *why*, not restating the obvious.
- Branding: use the palette and assets in `config/branding/`; do not introduce
  unrelated colors or third-party logos.
- Never commit secrets, signing keys, tokens, passwords, or proprietary binaries.

## Pull requests

1. One logical change per PR.
2. Describe what changed and how you tested it.
3. Update documentation when behaviour changes.
4. Run `./scripts/validate-iso.sh` if you changed the ISO.
5. Do not bump the version or edit release notes unless asked.

Maintainers review for correctness, security, licensing, and coherence with the
distribution's identity. We may ask for changes; that is normal.

## Commit messages

Use an imperative subject under 72 characters, then a body explaining the reason.
Examples:

```
Fix NVIDIA detection when the audio controller follows the GPU
Add Btrfs snapshot guidance to the troubleshooting guide
```

## Licensing

By contributing, you agree that code is licensed under MIT and artwork and
documentation under CC BY-SA 4.0, and that you have the right to submit it. Do not
copy code or assets from projects with incompatible licenses. Preserve upstream
attribution.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
