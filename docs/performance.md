# Performance and resource use

Aureon 1.3 “Delfino” is tuned to stay responsive on 2–4 GiB laptops without
removing security features. This page separates **design changes**, **targets**,
and **measured results**. Numbers are only listed when they came from a real
boot of the image.

## What changed in 1.2

| Area | Change |
|---|---|
| KDE animations | `AnimationDurationFactor=0.6` instead of 1.0 |
| Compositor effects | Blur and contrast effects are off by default; scale/slide/fade remain |
| Compositor | OpenGL, low-latency policy, 60 FPS cap, tearing allowed for full-screen games |
| Journal | Persistent journal capped at 200 MiB / 7 days |
| Low memory | zram swap at 25% of RAM (zstd), earlyoom with desktop-aware exclusions |
| Boot wait | `NetworkManager-wait-online.service` disabled; NetworkManager still starts |
| Startup apps | Only `aureon-first-login` is added; no vendor daemons are installed |
| Gaming packages | Removed by the installer for Minimal and Standard profiles |
| Security | AppArmor, UFW, signed APT metadata, and automatic security updates remain enabled |

## Targets

| Metric | Target | Notes |
|---|---:|---|
| Idle RAM (live desktop, 4 GiB VM) | ≤ 1.4 GiB | Plasma 6 + one panel, no browser |
| Idle CPU (10 s average) | ≤ 3% | QEMU/KVM, `psutil` sampling |
| Running system services | ≤ 130 | `systemctl list-units --type=service --state=running` |
| Boot to graphical target | ≤ 45 s | QEMU/KVM, cold ISO boot |
| Root filesystem after install | ≤ 9 GiB | No user data, no Flatpak apps |
| `aureon --version` cold start | ≤ 120 ms median | Python CLI, warm page cache |
| Login to painted desktop | ≤ 10 s | SDDM → Plasma, measured manually if instrumented |

## Measurement method

`aureon-benchmark` collects the real values:

```bash
aureon-benchmark
aureon-benchmark --json /tmp/aureon-benchmark.json
```

On the live ISO, `aureon-benchmark.service` runs once after `graphical.target`
and writes the same JSON to `/dev/ttyS0`, so the QEMU/KVM serial log contains
the measurement for that boot. The service is conditioned on `/run/live/medium`
and does not run on installed systems.

The script reports:

- distribution, kernel, session type, CPU model/cores/threads
- idle CPU over 3 seconds
- total/used/available RAM and swap
- `systemd-analyze` startup and graphical-target times
- running service count and names
- root disk usage and installed package count
- five cold `aureon --version` startup samples with the median

It does **not** produce a synthetic “score”, and it does not disable AppArmor,
UFW, updates, or encryption to improve a number.

## Measured results (QEMU/KVM, 4 GiB, 2 vCPU)

Captured automatically by `aureon-benchmark.timer` from a 1.2 live desktop,
with Welcome open and no terminal:

| Metric | Actual | Target | Result |
|---|---:|---:|---|
| Idle CPU (3 s sample) | 0.0% | ≤ 3% | Pass |
| RAM used | 1.11 GiB of 3.8 GiB (29.0%) | ≤ 1.4 GiB | Pass |
| Boot to startup complete | 13.11 s | ≤ 45 s | Pass |
| Boot to graphical target | 9.15 s | — | Pass |
| Running services | 18 | ≤ 130 | Pass |
| Installed packages in image | 1500 | — | Informational |
| Root disk use (live overlay) | 1.6% | — | Not an installed-size figure |
| `aureon --version` median | 158.9 ms | ≤ 120 ms | Miss |

The CLI target is deliberately not adjusted after the fact. The 158.9 ms
median is a real Python interpreter + import cost; reducing it requires a
lazy-import refactor in a later release. The RAM figure includes the Welcome
Center; a panel-only session is lower.

These are QEMU/KVM numbers on an AMD Ryzen 5 1600 host. They are not laptop
battery-life measurements. The final rebuilt image’s values are in
[`docs/test-report.md`](test-report.md).

## Physical hardware caveat

QEMU/KVM results are not laptop results. Battery, suspend/resume, Wi-Fi,
Bluetooth, keyboard backlight, fan curves, and hybrid graphics must be tested
on physical hardware; see [`docs/laptop.md`](laptop.md).
