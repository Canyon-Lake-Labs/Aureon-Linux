# Claude responsibilities

Claude owns application implementation support, visual identity, artwork,
UI/QML, KDE customization, installer polish, code review, and bug fixing.

## Model policy

Use **Claude Sonnet only**:

- Sonnet models supported by the installed CLI, currently expected to be the
  latest Sonnet available after login.
- Never Opus.
- Never Haiku.
- Never an automatic fallback to Opus/Haiku.
- No `--fallback-model` to a non-Sonnet model.

If Sonnet is unavailable, stop and report it. Do not silently switch.

## Current status

`claude auth status` returns `loggedIn: false`, `authMethod: none`. The CLI
cannot refresh OAuth. Sonnet is unavailable. Claude tasks are marked **BLOCKED**
in `TASKS.md`.

To resume:

```bash
claude auth login
claude -p --model sonnet "confirm model and print SONNET_OK"
```

Then claim the blocked tasks, work on a branch or isolated directory, and hand
off to DeepSeek for review.

## Assignment when available

- New logo/icon/master artwork and wallpaper family.
- Plasma look-and-feel, SDDM, splash, GRUB/Plymouth artwork review.
- Laptop Manager, Hardware Center, Performance Tuner UI implementation.
- Control Center and Software Center UX.
- Calamares branding/QSS and profile page polish.
- Code review and bug fixing.

## Rules

- Read all instruction files first.
- Use real backends; no placeholder controls.
- Never add arbitrary root execution; use `aureon-helper` whitelisted actions.
- Do not overwrite DeepSeek-owned files without coordination.
- Commit on a branch; DeepSeek integrates.
