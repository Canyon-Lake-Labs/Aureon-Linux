# Installing Aureon Server

Run from the live ISO console menu → **Install** (`/usr/sbin/aureon-server-install`,
root, interactive terminal required; there is **no unattended mode**).

## What it does (exact behaviour)

1. Lists whole disks via `lsblk`. **Never offered:** the disk holding the live
   medium or `/`, any disk with the `AUREON_SERVER` label or mounted
   filesystems, read-only disks, disks under 8 GiB. Reasons are printed.
2. Asks: hostname, timezone, admin user, SSH public key and/or password (at
   least one), layout, whether to enable SSH, whether to enable Cockpit.
3. Prints a summary, then requires typing the **device path** and then `ERASE`.
   Anything else aborts before the disk is touched.
4. Partitions the **whole** disk with GPT (`sfdisk`): UEFI → 512 MiB ESP;
   BIOS → 1 MiB `bios_grub`; optional 1 GiB `/boot` (LUKS layout only); root;
   optional `/home` (remaining space).
5. Layouts: (1) ext4 root; (2) ext4 root + separate `/home`; (3) LUKS2 root with
   unencrypted ext4 `/boot` (passphrase prompted at each boot). 3 and 2 are
   mutually exclusive.
6. Copies the system with `rsync -aHAXx` from the mounted live squashfs
   (not a debootstrap; the installed package set equals the ISO).
7. In a chroot: fstab/crypttab by UUID, hostname, timezone, admin user
   (`sudo` group; root locked; password via `chpasswd` stdin only), removes the
   live-only getty drop-ins, enables NetworkManager, chrony, ufw, fail2ban,
   unattended-upgrades, the update timer and first-boot check; SSH and Cockpit
   only if chosen (and then the UFW rule is added); `update-initramfs`.
8. GRUB: UEFI → `grub-install --target=x86_64-efi --uefi-secure-boot
   --force-extra-removable` (shim-signed; removable path as fallback); BIOS →
   `grub-install --target=i386-pc`; then `update-grub`.
9. Unmounts everything (including on failure) and closes LUKS.

## Safety notes

- Log: `/var/log/aureon-server-install.log` (commands and output; never the
  password, key or passphrase — secrets are passed on stdin only).
- On failure after partitioning the target disk is in an undefined state; the
  installer says so and the original data is already gone. It does not retry.
- Not supported: RAID/LVM layouts, installing alongside other OSes, resizing,
  Secure Boot with a self-managed key, non-amd64.
- If no SSH key and no password were both supplied the installer will not continue.
  With a key and no password the admin gets passwordless sudo (key-only account).
