# Building Aureon Linux

The ISO is built inside a disposable Debian 13 container. The host needs Docker
(or Podman with Docker compatibility), ~25 GB free disk, and network access to a
Debian mirror. No root privileges are required on the host.

## Quick start

```bash
git clone https://github.com/Canyon-Lake-Labs/Aureon-Linux.git
git clone https://github.com/Canyon-Lake-Labs/software.git
cd Aureon-Linux
./build/build-iso.sh
```

The software repository must be next to `Aureon Linux`, or set
`AUREON_SOFTWARE_DIR=/path/to/software`.

Outputs in `out/`:

```
aureon-linux-1.0-cascade-amd64.iso
aureon-linux-1.0-cascade-amd64.iso.sha256
aureon-1.0.0-packages.txt          # full package inventory
aureon-1.0.0-build-info.json       # versions, kernel, timestamp
repo/                              # signed APT repository metadata + debs
build.log
```

## Pipeline

1. **Test** — the `software` suite runs on Debian 13 with PySide6, including
   headless Qt smoke tests.
2. **Assets** — wallpapers, icons, sounds, GRUB/Plymouth/SDDM/Calamares art are
   generated deterministically by `config/branding/generate-assets.py`.
3. **Packages** — `software/packages/build-debs.sh` builds six binary packages;
   `packages/build-packages.sh` builds the keyring, metapackages, and repo
   package. `repository/make-repo.sh` creates and signs APT metadata.
4. **Bootstrap** — `debootstrap` creates a minimal trixie rootfs from
   main/contrib/non-free/non-free-firmware.
5. **Packages** — every entry in `iso/packages.list` is validated before
   installation; a missing package fails the build.
6. **Overlay** — branding, KDE configuration, SDDM, GRUB, Plymouth, Calamares,
   security policy, systemd units, and the live account.
7. **Finalise** — services enabled, machine-id reset, logs and caches cleaned,
   initramfs rebuilt.
8. **Squashfs** — zstd-compressed read-only filesystem.
9. **ISO** — `grub-mkrescue` creates a hybrid BIOS/UEFI image with the Aureon
   GRUB theme and live kernel command line.
10. **Manifest** — SHA-256, package inventory, and build metadata.

## Reproducibility

- Asset generation is seeded and deterministic.
- Debian package versions depend on the mirror snapshot at build time. For
  bit-for-bit reproducibility, pin a Debian snapshot date (not yet automated).
- The ISO contains a build timestamp in `build-info.json` and `.disk/info`.
- `SOURCE_DATE_EPOCH` support is planned.

## Configuration map

| Path | Purpose |
|---|---|
| `iso/packages.list` | Packages installed in the live/installed system |
| `iso/packages.proprietary.list` | Optional proprietary components (not installed) |
| `config/kde/` | Color schemes, look-and-feel, splash, SDDM, skel |
| `config/boot/` | GRUB menu/theme, Plymouth, installed GRUB defaults |
| `config/installer/calamares/` | Installer sequence, modules, branding |
| `config/security/` | AppArmor/UFW defaults, unattended-upgrades, polkit, sysctl |
| `config/systemd/` | Update-check timer and service |
| `packages/` | Metapackages and archive keyring |
| `repository/` | APT repository metadata generation |
| `kernel/` | Gaming kernel config fragments and build recipe |

## Signing

`packages/build-packages.sh` creates an RSA-4096 signing key in
`build/cache/secrets/gnupg` on first run. The **private key never leaves the
build environment** and is never committed. The public key becomes
`aureon-archive-keyring.gpg`, is installed in the ISO, and is used to sign
`Release` → `InRelease` and `Release.gpg`.

In CI, provide the key through the `AUREON_GPG_PRIVATE_KEY` secret and import it
before the build. Without the secret, CI produces unsigned development artifacts
that are clearly labelled and never published as Stable.

## Validation

```bash
./scripts/validate-iso.sh out/aureon-linux-1.0-cascade-amd64.iso
./scripts/qemu-smoke-test.sh out/aureon-linux-1.0-cascade-amd64.iso
```

`validate-iso.sh` checks the checksum, ISO 9660/El Torito structures, EFI boot
image, GRUB config, kernel/initramfs/squashfs presence, squashfs integrity, and
`os-release` identity inside the image.

`qemu-smoke-test.sh` boots the ISO under QEMU/KVM with OVMF, captures the serial
console and a screenshot, and verifies that the live session reaches the
graphical target. It never claims to test physical hardware.

## CI

`.github/workflows/build.yml` validates configuration and builds a development
ISO, uploading it as a workflow artifact with checksums. Tagged releases run
`.github/workflows/release.yml`, which requires the signing secret and a manual
approval environment before publishing. Pull requests run only validation and
tests, not a full ISO build, to conserve runner minutes.

## Known build limitations

- Secure Boot signing of the ISO is not implemented.
- The Debian base is not snapshot-pinned.
- ARM64 is not supported.
- Building without network access requires a pre-populated apt cache and is not
  documented at 1.0.
