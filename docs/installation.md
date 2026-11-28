# Installing Aureon Linux

## 1. Download and verify

Download `aureon-linux-1.0-cascade-amd64.iso` and its `.sha256` file from the
release page. Verify before writing:

```bash
sha256sum -c aureon-linux-1.0-cascade-amd64.iso.sha256
```

The ISO is a hybrid image: it boots on UEFI and legacy BIOS systems.

## 2. Write a USB drive

Use a drive of at least 4 GB. **This erases the drive.**

```bash
# Linux — replace /dev/sdX with the USB device, not a partition
sudo dd if=aureon-linux-1.0-cascade-amd64.iso of=/dev/sdX bs=8M status=progress oflag=sync

# Or use a graphical tool
sudo apt install mintstick     # then open "USB Image Writer"
```

On Windows use Rufus (DD mode) or balenaEtcher. On macOS use `dd` with
`/dev/rdiskN` or balenaEtcher.

## 3. Boot the live session

Enter your firmware boot menu (usually F12, F11, F8, or Esc) and choose the USB
device. The GRUB menu offers:

- **Live Desktop** — test Aureon without touching a disk.
- **Install Aureon** — boots the live desktop and starts Calamares automatically.
- **Safe Graphics** — adds `nomodeset` for problematic GPUs.
- **Verbose boot** — shows kernel messages.

The live account (`aureon`) has no password and passwordless sudo **only for the
live session**. The installer removes the account and the sudo rule from the
installed system.

> **Secure Boot:** the current ISO bootloader is not signed by Canyon Lake Labs.
> Either disable Secure Boot for installation, or enroll the Debian shim/MOK
> after installation. Signed ISO artifacts are planned; see
> [release-notes.md](release-notes.md).

## 4. Install

Start **Install Aureon Linux** from the desktop, the application menu, or the
GRUB entry. Calamares walks through:

1. **Welcome** — checks storage and RAM.
2. **Language and keyboard**.
3. **Partitioning** — erase disk, replace a partition, install alongside, or
   manual. ext4, Btrfs, and XFS are supported; LUKS full-disk encryption is
   available.
4. **User account** — name, username, hostname, password. The hostname
   convention is `aureon-<role>` (for example `aureon-workstation`).
5. **Summary** — confirms exactly what will happen.
6. **Install** — unpacks the live filesystem, installs the bootloader, rebuilds
   the initramfs, and removes live-only configuration.
7. **Finish** — reboot.

### Suggested layouts

**UEFI, single disk, ext4**

| Partition | Size | Type | Mount |
|---|---|---|---|
| ESP | 1 GiB | FAT32 | `/boot/efi` |
| Root | rest | ext4 | `/` |
| Swap | 8 GiB or swap file | swap | — |

**UEFI, Btrfs with snapshots**

| Partition | Size | Type | Mount |
|---|---|---|---|
| ESP | 1 GiB | FAT32 | `/boot/efi` |
| Root | 60–100 GiB | Btrfs | `/` (`noatime,compress=zstd:3`) |
| Home | rest | Btrfs or ext4 | `/home` |

Snapper is installed for Btrfs systems. Create a baseline snapshot after first
boot:

```bash
sudo snapper -c root create --description "fresh install"
```

**Dual boot** — keep Windows' ESP and choose “Install alongside”. Aureon adds a
GRUB entry for Windows; BitLocker may require recovery-key entry after changing
the boot order.

## 5. First boot

The Welcome Center opens on first login. Recommended order:

1. Install available security updates.
2. Check **Drivers**.
3. Install gaming software if wanted.
4. Choose a wallpaper and accent.

If the desktop does not appear, switch to a TTY with `Ctrl+Alt+F3` and inspect:

```bash
systemctl status sddm
journalctl -b -p warning --no-pager
aureon doctor
```

## 6. Firmware and microcode

Intel and AMD CPU microcode packages are installed. Firmware updates for
supported devices are available through `fwupd`:

```bash
fwupdmgr get-devices
fwupdmgr refresh
fwupdmgr update
```

## Minimum and recommended hardware

| | Minimum | Recommended |
|---|---|---|
| CPU | x86-64 dual core | x86-64 quad core or better |
| RAM | 2 GiB (low-resource profile) | 8 GiB |
| Disk | 20 GiB | 60 GiB SSD |
| GPU | Any Mesa-supported GPU | AMD RADV, Intel ANV, or NVIDIA with proprietary driver |
| Firmware | BIOS or UEFI | UEFI |

The live ISO needs about 4 GiB of RAM to run comfortably; the installed system
runs KDE Plasma on 2 GiB with the low-resource profile.

## Unsupported at 1.0

- Secure Boot validation on physical hardware (see above).
- arm64, RISC-V, and 32-bit x86.
- Full-disk encryption combined with hibernation.
- NVIDIA Optimus PRIME render offload is documented but not hardware-tested by
  Canyon Lake Labs.
