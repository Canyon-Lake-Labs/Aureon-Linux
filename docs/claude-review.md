# Claude review of the v1.2 baseline

Reviewer: Claude Sonnet 5.5 · Date: 2026-11-28 · Scope: Aureon-Linux config/installer, software apps and aureonlib.
No commits or pushes were made. No physical hardware was used.

## Findings and fixes

Files in `lib/aureonlib`, `cli` and `debian` are DeepSeek-owned; these edits need DeepSeek to integrate and verify.

| Area | Finding | Fix |
|------|---------|-----|
| `cli/aureon-helper` profile-set | "installed" check was wrong; installing a package with no candidate failed the whole action | `installed_pkg()` / `has_candidate()`; only missing, available packages installed; only installed ones removed |
| `tuning.py` | Unsupported governor/EPP aborted mid-apply; Gaming text overstated | Per-step skip with log, failure returned; text made honest |
| `backup.py` | `-C /` placed after `--files-from` so tar exited non-zero (found by new test); archive could include itself; truncated archive left on error | Argument order fixed, self/list excluded, partial archive removed |
| `cleaner.py` | Home cache size double counted own targets; trash `info` orphans | Keep/own sets, sibling `info` cleared |
| `network.py` | nmcli `\:` escapes broke SSID/connection names; Bluetooth toggled via service stop; disconnect could pick wrong device | `split_terse`, helper `bluetooth-power`, require connected state |
| `hardware.py` | Charge-based batteries shown as energy; negative current | `charge_based`, `wh_*`, `watts`, `abs()` |
| Laptop Manager | Synchronous probes every 4 s on GUI thread; privileged call per slider tick; combos reset each refresh; first LED always used; `N/A%` and wrong units | Worker-thread gather, 250 ms debounce, combos only repopulated on change, selected LED, honest text |
| Hardware Center | Unchecked `Popen` launchers (fake buttons when missing) | `launch()` helper; NVIDIA button gated |

Already correct, unchanged: helper `backlight-set`/`led-set` path validation, `recovery.py`, Calamares `instances:`, both packagechooser configs, stock `contextualprocess` (YAML escapes consistent), `shellprocess`, `branding.desc`. `packagechooserq` is not referenced anywhere.

## Tests

`docker run --rm -v /mnt/cll-storage/aureon/software:/src -w /src -e QT_QPA_PLATFORM=offscreen -e HOME=/tmp aureon-builder:1.2.0 python3 -m pytest -q -p no:cacheprovider` → 35 passed (30 baseline + 5 in `tests/test_review.py`: nmcli splitting, both battery unit models, tuning skip behaviour, backup self-exclusion).

## Remaining risks

- Not reviewed in depth: control-center, network-manager, backup, recovery, system-cleaner, terminal, performance-tuner, update-manager UIs; several still call `QApplication.processEvents()` and some do blocking work on the GUI thread (`system.cpu_info` blocks ~150 ms).
- Wi-Fi password is passed on the nmcli argv (visible in `ps` briefly); needs a stdin/`--ask` or keyfile approach in `util.run`.
- Visual assets and `generate-assets-v2.py` were not re-reviewed or regenerated.
- Calamares config was reviewed statically only; the ISO was not rebuilt and no install was run after these edits.
- No physical hardware testing (battery, backlight, keyboard LED, hybrid GPU, Bluetooth).

## DeepSeek must

1. Integrate the edits to `cli/aureon-helper`, `tuning.py`, `backup.py`, `cleaner.py`, `network.py`, `hardware.py`.
2. Rebuild the ISO and re-run validation and an install test.
3. Address the Wi-Fi password argv issue and finish the app review listed above.
