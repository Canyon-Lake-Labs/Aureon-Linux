# Hardware support

Aureon targets modern x86-64 desktops, laptops, and gaming PCs, plus virtual
machines. Support is provided by Debian's kernel, firmware, Mesa, and vendor
drivers; Canyon Lake Labs does not patch hardware support into the kernel at 1.0.

## Baseline

| Component | Requirement |
|---|---|
| CPU | x86-64 with SSE2; dual core minimum, quad core recommended |
| RAM | 2 GiB minimum with low-resource profile, 8 GiB recommended |
| Disk | 20 GiB minimum, 60 GiB SSD recommended |
| Firmware | UEFI (preferred) or legacy BIOS; GPT supported |
| Graphics | VGA/HDMI/DisplayPort output supported by i915/xe, amdgpu, nouveau, or NVIDIA |
| Network | Wired or Wi-Fi supported by in-tree drivers |
| Audio | Intel HDA, AMD HDA, USB audio via PipeWire |

## Graphics matrix

| Vendor | Driver | Status |
|---|---|---|
| AMD | `amdgpu` + RADV | Supported; Mesa from Debian |
| Intel | `i915` / `xe` + ANV | Supported; Mesa from Debian |
| NVIDIA | `nouveau` | Boots; limited 3D performance, no CUDA |
| NVIDIA | `nvidia-driver` | Supported via optional non-free install |
| NVIDIA | `nvidia-open-kernel-dkms` | Turing (RTX 20xx) and newer |
| VirtualBox | `vboxvideo` | Basic; 3D acceleration not tested |
| VMware | `vmwgfx` | Basic |
| QEMU/KVM | virtio-gpu, std VGA | Tested (Cascade ISO smoke test) |
| Software | `llvmpipe` / `lavapipe` | Works; slow |

## What Canyon Lake Labs has actually tested

At the 1.0 release:

- ISO generation on Debian 13 inside Docker.
- ISO structure, hybrid BIOS/UEFI boot records, squashfs integrity, checksums.
- QEMU/KVM boot with UEFI (OVMF) and BIOS, live desktop reachability, SDDM
  autologin, Plasma startup, installer launch, and the Aureon applications.
- APT, Flatpak detection, and the `aureon` CLI inside the built root filesystem.

**Not tested on physical hardware by Canyon Lake Labs at 1.0:** NVIDIA GPUs,
AMD GPUs, Intel GPUs, Wi-Fi cards, Bluetooth, printers, suspend/resume, Secure
Boot, and firmware updates. Do not treat the matrix above as a guarantee.
Community reports are essential; open an issue with `lspci -nnk`, `aureon
doctor`, and `dmesg`.

## Laptops

- Hybrid graphics: see [nvidia.md](nvidia.md#prime-and-hybrid-laptops).
- Power management: `power-profiles-daemon`, `upower`, and `tlp` (optional) are
  available. Aureon defaults to `power-profiles-daemon`.
- Fingerprint readers: not configured; `fprintd` can be installed manually.
- Suspend/resume depends on firmware and GPU; test before relying on it.

## Virtual machines

- **QEMU/KVM:** use virtio-vga or std VGA, 4 GiB RAM, 2 vCPUs, UEFI (OVMF) or
  BIOS. 3D acceleration is optional; llvmpipe works.
- **VMware/VirtualBox:** install guest tools from the Software Center if needed;
  Secure Boot and 3D acceleration are not validated.

## Firmware and microcode

`fwupd`, `intel-microcode`, and `amd64-microcode` are installed. Use
`fwupdmgr get-devices` and `fwupdmgr update` for supported firmware. Firmware
updates carry real risk; read the vendor notes first.

## Low-resource profile

The `aureon-lowresource` metapackage installs a lighter Plasma set and X11
session. For very old hardware, consider:

```bash
sudo apt install aureon-lowresource
```

and disable desktop effects in System Settings → Desktop & Wallpaper/Compositor.
The standard KDE desktop remains usable on 2 GiB with effects reduced.

## Reporting hardware

Include:

```bash
aureon hardware
aureon doctor
lspci -nnk
lsusb
dmesg | grep -iE "error|firmware|amdgpu|i915|nvidia"
```

State whether the system is physical or virtual, and the exact model.
