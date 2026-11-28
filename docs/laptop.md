# Laptops and power management

Aureon 1.2 adds a dedicated **Aureon Laptop Manager** and a single-owner power
policy. This page states what is implemented, what is detected, and what has
actually been tested.

## Implemented

- Battery percentage, charging state, time estimate, energy, power draw,
  voltage, cycle count, and design/full capacity health where the kernel exposes
  them (`/sys/class/power_supply`).
- AC online state.
- Screen brightness via `/sys/class/backlight` with a privileged helper that
  re-validates the device and percentage.
- Keyboard backlight/LED control where `/sys/class/leds` exposes it.
- Power-profiles-daemon profiles: power-saver, balanced, performance. Gaming
  maps to performance; it is not a fourth firmware profile.
- Conflict detection for TLP, tuned, thermald, auto-cpufreq, and
  power-profiles-daemon. Aureon ships power-profiles-daemon by default and does
  not enable TLP or auto-cpufreq.
- Wi-Fi and Bluetooth radio status and control through NetworkManager,
  `bluetoothctl`, and rfkill.
- Thermal zones, hwmon temperatures, fan tachometers, and throttle counters.
- Hardware Center GPU/CPU/storage/SMART diagnostics.
- Performance Tuner only exposes governors/EPP values the kernel lists and
  never applies them at boot.

## Not implemented

- Fan-curve or voltage control. No validated portable interface exists across
  vendors, and writing unsupported EC registers can damage hardware.
- Automatic overclocking. The `nvidia-smi`/amdgpu tuning interfaces are read-only
  in 1.2.
- A custom laptop daemon. Aureon uses the kernel, upower,
  power-profiles-daemon, NetworkManager, BlueZ, and thermald when the user
  installs it.

## Tested

| Area | Environment | Result |
|---|---|---|
| Battery reporting | QEMU/KVM | No battery device; UI reports “desktop / no battery” correctly |
| Brightness | QEMU/KVM | No backlight device; control disabled with explanation |
| Power profiles | QEMU/KVM | `powerprofilesctl` availability and switching exercised where present |
| Thermal/fans | QEMU/KVM | QEMU does not expose real fans; absent sensors handled |
| Wi-Fi/Bluetooth | QEMU/KVM | E1000 Ethernet only; no physical radio to test |
| Suspend/resume | QEMU/KVM | Not validated |
| Hybrid graphics | QEMU/KVM | Not validated |
| Keyboard backlight | QEMU/KVM | Not validated |

Physical laptops are **not yet tested**. Do not treat QEMU results as laptop
certification. A hardware report is welcome under the project issue tracker.

## Recommended physical test checklist

1. Boot the live ISO; confirm battery, brightness, and radios in Laptop Manager.
2. Test suspend/resume and measure battery drain over 30 minutes.
3. Test Wi-Fi 5/6, Bluetooth audio, touchpad gestures, function keys, and
   external displays/USB-C docks.
4. On hybrid NVIDIA laptops, test PRIME offload after opting into the proprietary
   driver and enrolling a MOK if Secure Boot is enabled.
5. Record the model, firmware version, kernel, and result in the issue tracker.
