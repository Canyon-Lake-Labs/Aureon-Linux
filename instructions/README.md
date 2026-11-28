# Aureon v1.2 — Shared Agent Instructions

This directory is the coordination point for the two-agent Aureon team.

> **Status, 2026-11-28:** the installed Claude CLI reports
> `loggedIn: false` and cannot refresh its OAuth session. No Claude Sonnet
> model is available to this session. Per the project rules, no Opus or Haiku
> fallback was used. Claude-assigned tasks are marked blocked in `TASKS.md`;
> DeepSeek continues implementation and review. Re-authenticate with
> `claude auth login` and re-run the Claude tasks when Sonnet is available.

## Canonical project

- Distribution: **Aureon Linux 1.2 “Aurora”**
- Publisher: **Canyon Lake Labs**
- Base: Debian 13, amd64
- Desktop: KDE Plasma 6, Wayland default, X11 fallback
- Repositories:
  - `Canyon-Lake-Labs/Aureon-Linux` — base OS, ISO, installer, kernel/boot,
    KDE, security, power management, repository tooling.
  - `Canyon-Lake-Labs/software` — original applications, CLI, themes, icons,
    wallpapers, packaging.
- The old name “BaseOS” is retired; use **Aureon Linux**.

## Reading order

1. `README.md` (this file)
2. `ARCHITECTURE.md`
3. `DEVELOPMENT_RULES.md`
4. `AGENT_COORDINATION.md`
5. `TASKS.md`
6. `DEEPSEEK.md` or `CLAUDE.md`

Both agents read all eight before changing files.

## v1.2 priorities

1. Stability.
2. Lightweight performance.
3. Laptop compatibility.
4. Graphical installation.
5. Hardware support.
6. Visual redesign.
7. Gaming support.
8. Hardware tuning.
9. Original software ecosystem.
10. Documentation and publishing.

## Definition of done for v1.2

- New visual identity integrated end to end.
- Minimal, Standard, and Gaming profiles available.
- Installed and live systems build and boot.
- Calamares installer completes a real installation.
- Laptop Manager, Hardware Center, Performance Tuner, Control Center, Network
  Manager, Backup, Recovery, Update Center, System Cleaner, and Terminal are
  functional (no fake buttons).
- Performance measurements are captured from real runs, not invented.
- Unsigned/Secure Boot and untested hardware are clearly labelled.
- Both repositories are committed and pushed.
- An ISO is built, validated, booted, and installation-tested in QEMU/KVM.
- Final report is honest about blockers.

## Non-negotiables

- No hardcoded passwords, private keys, tokens, or credentials in repos or ISOs.
- Never apply overclocking or tuning settings automatically at boot.
- Never disable AppArmor, UFW, Secure Boot, or disk encryption merely for
  benchmark gains.
- Never redistribute NVIDIA, Steam, Discord, or other restricted software
  without the vendor's terms.
- Do not claim laptop/hardware support without testing; QEMU-only is not
  physical validation.
- Do not create a third repository.
