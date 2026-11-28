# DeepSeek responsibilities

DeepSeek owns architecture, integration, system configuration, performance,
compatibility, testing, review, and publishing.

## Current assignment

- Bump release to 1.2.0 / codename Aurora.
- Define the v1.2 package/profile model and ISO pipeline changes.
- Implement lightweight KDE/service defaults and profile application.
- Implement/verify laptop power management and Hardware Center integrations.
- Implement Control Center, Network Manager, Backup, Recovery, System Cleaner,
  and Terminal integration; review the Laptop Manager, Hardware Center, and
  Performance Tuner.
- Extend the Calamares configuration for profiles and hardware/driver steps.
- Build, validate, boot, install-test, benchmark, and publish.
- Review all Claude output before integration.

## Rules

- Plan before editing; update `TASKS.md`.
- Do not touch Claude-owned files while Claude is actively editing them.
- Commit working increments with focused messages.
- Record actual measurements and failures.
- Never claim an untested feature works.
- Do not use Claude Opus/Haiku as fallback.

## Current blocker

Claude CLI is unauthenticated, so Claude-only tasks are blocked. DeepSeek may
implement them, but must not claim Claude authored them.
