# Intel graphics

Aureon uses Intel's open-source kernel driver and Mesa. No proprietary driver is
required.

## Components

| Layer | Package / component |
|---|---|
| Kernel driver | `i915` (older) or `xe` (newer, where enabled) |
| Firmware | `firmware-linux`, `firmware-intel-sound` |
| OpenGL | `libgl1-mesa-dri`, `mesa-utils` |
| Vulkan | `mesa-vulkan-drivers` (ANV) |
| Video | VA-API via `intel-media-va-driver` (optional) |
| Microcode | `intel-microcode` (installed) |

## Verify

```bash
lspci -nnk | grep -A3 VGA
glxinfo -B | grep -E "renderer|OpenGL"
vulkaninfo --summary | grep -E "deviceName|driverName"
```

Expected: `i915` or `xe`, an `Intel` OpenGL renderer, and ANV for Vulkan.

## Hardware video

For VA-API acceleration in browsers and players:

```bash
sudo apt install intel-media-va-driver vainfo
vainfo
```

Enable hardware acceleration in Firefox (`about:config` →
`media.ffmpeg.vaapi.enabled = true`) and in supported players.

## Hybrid Intel + NVIDIA

Many laptops use Intel for the desktop and NVIDIA for games. The Intel GPU is
the default provider; see [nvidia.md](nvidia.md) for PRIME offload.

## Troubleshooting

| Symptom | Action |
|---|---|
| `llvmpipe` renderer | Install `libgl1-mesa-dri`; check for `nomodeset` |
| Vulkan missing | Install `mesa-vulkan-drivers`; check `vulkaninfo` |
| No audio on new laptop | `firmware-intel-sound` and `alsa-ucm-conf` are installed; check `dmesg` |
| Very new GPU unsupported | Debian 13's 6.12 kernel may be too old; report the model |

Include `lspci -nnk`, `dmesg | grep -i i915`, and `vainfo` output in reports.
