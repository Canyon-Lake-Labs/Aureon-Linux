# NVIDIA on Aureon

Aureon supports NVIDIA GPUs through Debian's `non-free` repository. The
proprietary driver is **not** bundled in the ISO and is never installed without
your consent.

## Licensing, in plain language

- The NVIDIA kernel module and userspace driver are **proprietary** software
  governed by the NVIDIA license. Debian distributes them from `non-free`.
- Aureon does not redistribute NVIDIA binaries; APT downloads them from Debian.
- The **open kernel modules** (`nvidia-open-kernel-dkms`) are open source, but
  the userspace driver remains proprietary. They support Turing (RTX 20 series)
  and newer.
- CUDA is governed by the NVIDIA CUDA EULA and is a multi-gigabyte developer
  package.

By installing, you accept NVIDIA's license. If you do not accept it, use the
open-source `nouveau` driver (limited performance, no CUDA).

## Install

Graphical: **Welcome Center → Drivers → Install NVIDIA driver**, or **Gaming
Center → GPU & drivers**.

Terminal:

```bash
aureon drivers              # detect GPU and show the recommendation
aureon drivers nvidia       # prints the license, asks for confirmation
sudo reboot
```

The helper installs `nvidia-driver`, `nvidia-settings`, and `nvidia-smi` from
Debian. DKMS rebuilds the module for each kernel update; `linux-headers-amd64`
and `dkms` are installed.

Open kernel modules (Turing or newer):

```bash
sudo apt install nvidia-open-kernel-dkms nvidia-driver nvidia-settings
```

CUDA (developers only):

```bash
sudo apt install nvidia-cuda-toolkit
```

## Verify

```bash
nvidia-smi
lspci -nnk | grep -A3 VGA
aureon drivers
```

`nvidia-smi` should list the GPU and driver version. `lspci` should show
`Kernel driver in use: nvidia`.

If `nouveau` is still active after reboot:

```bash
cat /proc/cmdline
sudo dmesg | grep -i nvidia
```

Make sure no `nomodeset` or `nouveau.modeset=0` is on the kernel command line.

## Secure Boot

The proprietary NVIDIA module is not signed by Debian's Secure Boot key. With
Secure Boot enabled you must either:

1. Enroll a Machine Owner Key (MOK) and sign the module, or
2. Disable Secure Boot in firmware.

DKMS can sign modules automatically after MOK enrollment. The exact procedure
depends on firmware; `mokutil --import <key>.der` starts enrollment. Aureon does
not automate key enrollment because it requires physical confirmation at reboot.

## PRIME and hybrid laptops

On Optimus laptops the NVIDIA GPU is a secondary render device. Check providers:

```bash
xrandr --listproviders
```

- **On-demand offload:** run an application with
  `__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia <command>`.
- **NVIDIA-only mode:** use `nvidia-settings` → PRIME Profiles → Performance.
  This increases power use.
- **Wayland:** Plasma 6 uses the NVIDIA DRM device directly; offload variables
  still apply to individual applications.

Aureon's Gaming Center exposes `aureon drivers` status and a PRIME summary, but
does not silently switch GPU modes.

## NVIDIA Settings

`nvidia-settings` is installed and appears in the application menu. Use it for
fan curves, power limits, PRIME, and digital vibrance. Some options require the
NVIDIA-only mode.

## Uninstall

```bash
sudo apt remove nvidia-driver nvidia-settings nvidia-smi
sudo apt autoremove
sudo reboot
```

The open-source `nouveau` driver takes over after reboot. If Xorg fails, boot the
live ISO and remove the packages from a chroot, or choose “Safe Graphics”.

## Troubleshooting

| Symptom | Check |
|---|---|
| Black screen after install | Boot with `nomodeset`, remove the driver, or use an older kernel |
| `nvidia-smi` says “couldn't communicate” | Module not loaded: `sudo modprobe nvidia`; check `dmesg` |
| Games run on llvmpipe | `vulkaninfo --summary`; ensure `nvidia_icd.json` is present |
| Suspend/resume broken | Test with `nvidia-suspend.service`; report the GPU model |
| Secure Boot refuses the module | Enroll a MOK or disable Secure Boot |

Canyon Lake Labs has **not** hardware-tested every NVIDIA generation. Reports
with `lspci -nnk`, `nvidia-smi`, and `aureon doctor` output are welcome.
