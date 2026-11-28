# AMD graphics

Aureon uses the open-source AMD stack from Debian and Mesa. No proprietary
driver is required for desktop use, Vulkan, or gaming.

## Components

| Layer | Package / component |
|---|---|
| Kernel driver | `amdgpu` (in `linux-image-amd64`) |
| Firmware | `firmware-amd-graphics` (installed) |
| OpenGL | `libgl1-mesa-dri`, `mesa-utils` |
| Vulkan | `mesa-vulkan-drivers` (RADV) |
| Video decode | Mesa VA-API, `ffmpeg` |
| Monitoring | `radeontop` (optional), `sensors` |

## Verify

```bash
lspci -nnk | grep -A3 VGA
glxinfo -B | grep -E "renderer|OpenGL"
vulkaninfo --summary | grep -E "deviceName|driverName"
```

Expected: `amdgpu` as the kernel driver, `AMD Radeon ...` as the OpenGL
renderer, and RADV as the Vulkan driver.

## Useful environment variables

```bash
RADV_PERFTEST=gpl            # graphics pipeline library (supported titles)
mesa_glthread=true           # threaded GL dispatch
AMD_VULKAN_ICD=RADV          # force RADV when multiple ICDs exist
```

Aureon's **Performance** gaming profile sets `mesa_glthread` and disables
vblank waiting. It does not change global kernel parameters.

## Firmware

`firmware-amd-graphics` is installed and updated with the system. New GPU
support may require a newer kernel than Debian 13's 6.12 LTS; check
`dmesg | grep amdgpu` after a kernel update.

## Known limitations

- Very new GPUs may need a newer kernel/Mesa than Debian stable provides.
- HDMI 2.1 features depend on the display and kernel; VRR works on supported
  compositors.
- Overclocking is not exposed by Aureon. Use `corectrl` from the Software Center
  if you accept its risks.
- ROCm is not installed. It is a large, hardware-specific stack; install it
  manually from AMD's repository if needed.

## Troubleshooting

| Symptom | Action |
|---|---|
| `llvmpipe` renderer | Ensure `libgl1-mesa-dri` is installed and the GPU is not masked |
| No Vulkan device | Install `mesa-vulkan-drivers`; check `vulkaninfo` |
| Screen flicker / corruption | Try the X11 session, or a different kernel |
| GPU not detected | Check firmware and `dmesg`; the GPU may be too new for 6.12 |

Report issues with `lspci -nnk`, `dmesg | grep -i amdgpu`, and
`vulkaninfo --summary`.
