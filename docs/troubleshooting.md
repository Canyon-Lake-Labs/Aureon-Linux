# Troubleshooting

Start with:

```bash
aureon doctor
```

It checks the distribution identity, kernel, package database, disk space, RAM,
network, PipeWire, GPU driver, AppArmor, UFW, clock sync, and pending updates.

## Boot problems

### GRUB appears but the system does not boot

1. Select **Advanced options for Aureon Linux** and choose an older kernel.
2. If the disk is encrypted, ensure the passphrase is correct and the keyboard
   layout matches.
3. Boot the live ISO and inspect the installed system:

```bash
sudo cryptsetup open /dev/nvme0n1p2 aureon-root   # if LUKS
sudo mount /dev/mapper/aureon-root /mnt
sudo mount /dev/nvme0n1p1 /mnt/boot/efi
sudo arch-chroot /mnt
```

Then repair GRUB:

```bash
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=Aureon
update-grub
update-initramfs -u -k all
```

### Black screen after a graphics update

Boot with **Safe Graphics** (`nomodeset`) from the ISO or add `nomodeset` to the
kernel line in GRUB. Then:

```bash
sudo apt install --reinstall mesa-vulkan-drivers libgl1-mesa-dri
# NVIDIA:
sudo apt install --reinstall nvidia-driver
```

### The installer does not start

```bash
sudo calamares -d
```

The debug log appears in the terminal. Common causes: less than 14 GB free, an
unmounted ISO, or a read-only USB. Verify the ISO checksum.

## Desktop problems

### SDDM loop or login failure

```bash
systemctl status sddm
journalctl -b -u sddm --no-pager
```

Check that the home directory exists and is owned by the user. From a TTY:

```bash
ls -ld /home/<user>
sudo chown -R <user>:<user> /home/<user>
```

### Plasma starts with a default panel

The Aureon layout is applied on first login. If it did not apply:

```bash
plasma-apply-lookandfeel --apply com.canyonlakelabs.aureon
```

You can always right-click the desktop → **Enter Edit Mode** to rearrange.

### Wayland application problems

Log out, choose **Plasma (X11)** at the login screen, and retry. Report the app
and `aureon system` output. XWayland is installed for legacy apps.

## Audio

```bash
systemctl --user status pipewire pipewire-pulse wireplumber
pactl info
aplay -l
```

If no sink appears, check `alsamixer` (unmute), then:

```bash
systemctl --user restart wireplumber pipewire pipewire-pulse
```

## Network

```bash
nmcli device status
nmcli connection show --active
ping -c3 1.1.1.1
```

If Wi-Fi firmware is missing, check `dmesg | grep -i firmware`. Install
`firmware-iwlwifi`, `firmware-atheros`, `firmware-realtek`, or
`firmware-brcm80211` as appropriate.

## Package problems

```bash
sudo dpkg --configure -a
sudo apt-get -f install
sudo apt-get check
```

If APT reports a signature error, do not disable verification. Check the clock
(`timedatectl`), the mirror, and the keyring. A full disk is the most common
cause of a half-finished upgrade:

```bash
df -h /
sudo apt clean
```

## Btrfs rollback

Snapshots are not a substitute for backups. To roll back:

1. Boot the Aureon live ISO.
2. Do **not** mount the broken root read-write.
3. Identify the subvolume and snapshot:

```bash
sudo mount /dev/nvme0n1p2 /mnt
sudo btrfs subvolume list /mnt
```

4. Rename the broken subvolume and create a read-write snapshot of the good one:

```bash
cd /mnt
sudo mv @ @broken-$(date +%F)
sudo btrfs subvolume snapshot @snapshots/<id>/snapshot @
```

5. Reboot. Keep `@broken-*` until you have recovered your data.

## NVIDIA

See [nvidia.md](nvidia.md#troubleshooting). The short version: boot with
`nomodeset`, remove/reinstall the driver, and check `dmesg`.

## Logs to include in a report

```bash
aureon doctor
aureon system
journalctl -b -p warning --no-pager
cat /var/log/apt/history.log
lspci -nnk
```

Redact usernames, serial numbers, and any tokens before posting.


## Delfino network and audio diagnostics

Run these in a terminal; they read the live system and do not change it:

```bash
aureon network status
aureon network diagnose
aureon audio status
aureon audio diagnose
```

`network diagnose` reports NetworkManager, wpa_supplicant, rfkill, the wireless
interface state and DNS. `audio diagnose` reports ALSA cards, PipeWire devices,
services, UCM profiles and genuine kernel firmware requests.

For a Gemini Lake Chromebook, the ISO includes `firmware-sof-signed` and creates
the upstream-compatible `community/sof-glk.ri` link to Debian's `sof-apl.ri`.
That fixes the missing firmware name; it does not prove that the codec, topology
and UCM profile on a particular Chromebook are correct. Check `dmesg` and
`aureon audio diagnose` before changing kernel or codec configuration.
